"""Drives one Panel: pushes Tile state, handles taps."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_SERVICE_REGISTERED
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError, ServiceNotFound
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.util import dt as dt_util


from .const import (
    CONF_LAYOUT,
    CONF_NAME,
    CONF_PANEL_NAME,
    CONF_ROOM,
    CONF_ROOM_ENTITY,
    CONF_TILES,
    CONF_WEATHER,
    HOME_NAME,
    NO_ROOM_STATES,
    ROOM_SWITCH_DELAY,
    TIMER_TILE,
)
from .icons import resolve_icon
from .layout import (
    DETAIL_DOMAINS,
    LIST_DOMAINS,
    PRESETS,
    RUN_DOMAINS,
    SENSOR_DOMAINS,
    dashboards_from_entry,
    colour_of,
    icon_of,
    nickname_of,
)

_LOGGER = logging.getLogger(__name__)

ACK_TIMEOUT = 2.0  # seconds to wait for the Panel to ack a push before resending
MAX_ATTEMPTS = 5
MAX_MODES = 6  # mode buttons the Panel's Detail view has room for

HVAC_MODE_NAMES = {
    "off": "Off", "heat": "Heat", "cool": "Cool", "heat_cool": "Heat/Cool",
    "auto": "Auto", "dry": "Dry", "fan_only": "Fan",
}


def _mode_name(mode: str) -> str:
    return HVAC_MODE_NAMES.get(mode, mode.replace("_", " ").capitalize())


WEATHER_NAMES = {
    "partlycloudy": "Partly cloudy", "clear-night": "Clear night", "lightning-rainy": "Thunderstorms",
    "snowy-rainy": "Sleet", "windy-variant": "Windy", "pouring": "Heavy rain",
    "lightning": "Lightning", "exceptional": "Exceptional",
}
FORECAST_TIMEOUT = 5.0  # seconds to wait for a forecast
MAX_FORECAST_DAYS = 5  # rows the forecast Detail view has room for


def _condition_name(condition: str) -> str:
    return WEATHER_NAMES.get(condition, condition.replace("-", " ").capitalize())


# Supported-feature bits (homeassistant.components.media_player), by name.
MEDIA_PAUSE, MEDIA_SEEK, MEDIA_VOLUME_SET, MEDIA_PREVIOUS, MEDIA_NEXT = 1, 2, 4, 16, 32
MEDIA_TURN_ON, MEDIA_PLAY = 128, 16384

VOLUME_STEP = 5  # percent per press of the Detail view's - and +
TILE_ITEMS = 3  # open items a List tile lists before "+N more"
LIST_ITEMS = 6  # open items the list Detail view has room for
TODO_TIMEOUT = 5.0  # seconds to wait for a list's items


def _supports(state: State, flag: int) -> bool:
    """Whether the entity supports a feature; entities that do not say are assumed to."""
    features = state.attributes.get("supported_features")
    return True if features is None else bool(int(features) & flag)


def _temp(value: float) -> str:
    """A temperature without a pointless trailing .0."""
    return f"{round(float(value), 1):g}"


class PanelController:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.dashboards = dashboards_from_entry(entry.data, entry.options)
        self.current = 0  # index of the Dashboard the Panel shows; Home is 0
        self.detail: str | None = None  # entity whose Detail view the Panel shows, if any
        self.detail_nickname: str | None = None  # the Nickname of the Tile that opened it: the view's title
        # Setpoint last requested from the Detail view, until the entity reports a new state:
        # quick taps on + / - build on it instead of repeating the same step.
        self._requested_setpoint: float | None = None
        self.weather: str | None = entry.options.get(CONF_WEATHER)
        # Room detection (ticket 12): a sensor holding the Panel's Room, and whether the owner has Pinned the Dashboard.
        self.room_entity: str | None = entry.options.get(CONF_ROOM_ENTITY)
        self.pinned = False
        self._switch_timer: Callable[[], None] | None = None  # the pending switch to the Room's Dashboard
        # Open items of each to-do list on screen, as (uid, summary): what the Panel was last shown, so a tap on
        # row N ticks the item the user saw there. Refreshed before every push.
        self._todo: dict[str, list[tuple[str, str]] | None] = {}
        self._entities = {e for d in self.dashboards for e in d[CONF_TILES] if e and e != TIMER_TILE}
        self.node: str = entry.data[CONF_PANEL_NAME].replace("-", "_")
        self._seq = 0
        self.last_acked_seq = 0
        self._unsubs: list[Callable[[], None]] = []
        self._push_task: asyncio.Task | None = None
        self._ack_event = asyncio.Event()
        self._pending: set[int] = set()  # seqs of the current push not yet acked

    @callback
    def start(self) -> None:
        bus = self.hass.bus
        self._unsubs = [
            # The ESPHome integration registers the Panel's actions as services each time it
            # connects (after subscribing, so the Panel's events are no longer dropped).
            # That registration is the reliable "Panel is ready" signal; the firmware's own
            # connected event is dropped by ESPHome before the subscription exists.
            bus.async_listen(EVENT_SERVICE_REGISTERED, self._on_service_registered),
            bus.async_listen(EVENT_SERVICE_REGISTERED, self._on_status_service_registered),
            # The Panel asks for state every few seconds until it has some (see firmware).
            bus.async_listen(f"esphome.{self.node}_needs_state", self._on_needs_state),
            bus.async_listen(f"esphome.{self.node}_ack", self._on_ack),
            bus.async_listen(f"esphome.{self.node}_tap", self._on_tap),
            bus.async_listen(f"esphome.{self.node}_swipe", self._on_swipe),
            bus.async_listen(f"esphome.{self.node}_detail", self._on_detail),
            bus.async_listen(f"esphome.{self.node}_touch", self._on_touch),
            bus.async_listen(f"esphome.{self.node}_pin", self._on_pin),
            async_track_state_change_event(
                self.hass,
                [*self._entities, *([self.weather] if self.weather else [])],
                self._on_state_change,
            ),
        ]
        if self.room_entity:
            self._unsubs.append(
                async_track_state_change_event(self.hass, [self.room_entity], self._on_room_change)
            )
            self.current = self._target_dashboard()  # already in a Room at start-up: show it without waiting
        if self.hass.services.has_service("esphome", self._set_tile_service):
            self._schedule_push()

    @property
    def layout(self) -> str:
        return self.dashboards[self.current][CONF_LAYOUT]

    @property
    def tiles(self) -> list[str | None]:
        return self.dashboards[self.current][CONF_TILES]

    @property
    def _set_tile_service(self) -> str:
        return f"{self.node}_set_tile"

    @property
    def _set_layout_service(self) -> str:
        return f"{self.node}_set_layout"

    @callback
    def stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs = []
        self._cancel_switch()
        if self._push_task:
            self._push_task.cancel()

    @callback
    def _schedule_push(self) -> None:
        """Push the current Tile state, replacing any push still waiting for its ack."""
        if self._push_task:
            self._push_task.cancel()
        self._push_task = self.hass.async_create_background_task(
            self._push_until_acked(), f"esp_touch_panel push {self.node}"
        )

    async def _push_until_acked(self) -> None:
        """Resend until the Panel acks: right after a connect it may not be ready yet."""
        for attempt in range(1, MAX_ATTEMPTS + 1):
            self._pending = set()
            if not await self._push_all():
                return  # Panel offline: the next connect resends everything
            try:
                async with asyncio.timeout(ACK_TIMEOUT):
                    while self._pending:  # every message must arrive, not just the last
                        self._ack_event.clear()
                        await self._ack_event.wait()
                return
            except TimeoutError:
                _LOGGER.debug("No ack from %s for push (attempt %d)", self.node, attempt)
        _LOGGER.warning("Panel %s never acked the push", self.node)

    async def _push_all(self) -> bool:
        """Push the Layout then every Tile; False if the Panel is offline."""
        # Firmware older than ticket 03 has no set_status: skip it rather than block the Tiles.
        await self._call("set_status", self._status_payload())
        rects = [n for rect in PRESETS[self.layout] for n in rect]
        if not await self._call("set_layout", {"rects": rects}):
            return False
        # Before the Tiles, so the Panel never shows another Dashboard's countdowns in a Tile. Firmware older than
        # ticket 15 has no set_timer_tile: its Tiles still work (the Timer tile is then a plain "Timers" Tile).
        await self._call("set_timer_tile", {"index": self._timer_tile_number()})
        await self._refresh_todo()
        for number, entity_id in enumerate(self.tiles, start=1):
            if not await self._call("set_tile", self._tile_payload(number, entity_id)):
                return False
        # Last: the Panel tags taps with this index, so it must not change before the Tiles do.
        await self._call("set_dashboards", self._dashboards_payload())
        # Firmware older than ticket 08 has no set_detail: its Tiles still work without one.
        await self._call("set_detail", await self._detail_payload())
        return True

    async def _refresh_todo(self) -> None:
        """Read the open items of every to-do list the Panel is showing (a List tile or the open list view)."""
        lists = {e for e in (*self.tiles, self.detail) if e and e.split(".", 1)[0] in LIST_DOMAINS}
        ids = sorted(lists)
        # Together, so one slow list does not hold up the others (or the Tiles behind them).
        self._todo = dict(zip(ids, await asyncio.gather(*(self._open_items(e) for e in ids))))

    async def _open_items(self, entity_id: str) -> list[tuple[str, str]] | None:
        """The (uid, summary) of each open item, or None when Home Assistant cannot say."""
        try:
            async with asyncio.timeout(TODO_TIMEOUT):  # a slow list must not stall the push
                response = await self.hass.services.async_call(
                    "todo", "get_items", {"entity_id": entity_id, "status": "needs_action"},
                    blocking=True, return_response=True,
                )
            return [(str(i.get("uid") or i["summary"]), str(i["summary"])) for i in response[entity_id]["items"]]
        except (HomeAssistantError, ValueError, KeyError, TypeError, TimeoutError):
            _LOGGER.debug("Could not read the items of %s", entity_id)
            return None

    def _timer_tile_number(self) -> int:
        """The Tile number on this Dashboard that shows the timers; 0 when there is none."""
        return next((n for n, e in enumerate(self.tiles, start=1) if e == TIMER_TILE), 0)

    async def _detail_payload(self) -> dict:
        """The Detail view to show; an empty kind means the Dashboard is showing."""
        payload = {"kind": "", "title": "", "status": "", "note": "", "setpoint": "", "unit": "",
                   "range_min": 0.0, "range_max": 0.0, "step": 1.0, "current": 0.0, "has_current": False,
                   "active": False, "modes": [], "mode_index": -1, "art": "", "own": False,
                   "track": "", "artist": "", "position": 0.0, "duration": 0.0, "seekable": False,
                   "forecast": [], "condition": "", "items": []}
        if self.detail is None:
            return payload
        state = self.hass.states.get(self.detail)
        domain = self.detail.split(".", 1)[0]
        payload["kind"] = domain
        payload["title"] = self.detail_nickname or (state.name if state else self.detail)
        if state is None or state.state in ("unavailable", "unknown"):
            payload["status"] = "Unavailable"
            return payload
        if domain == "media_player":
            self._media_payload(state, payload)
        elif domain in LIST_DOMAINS:
            self._list_payload(state, payload)
        elif domain == "weather":
            payload["status"] = _condition_name(state.state)
            payload["condition"] = state.state  # the Panel draws the background for it
            if (temp := self._number(state.attributes.get("temperature"))) is not None:
                payload["setpoint"] = _temp(temp)
                payload["unit"] = self.hass.config.units.temperature_unit
            payload["forecast"] = await self._forecast(state)
        else:
            self._climate_payload(state, payload)
        return payload

    def _media_payload(self, state: State, payload: dict) -> None:
        payload["status"] = _mode_name(state.state)
        payload["active"] = state.state == "playing"
        attrs = state.attributes
        # The Panel's own player has no title or art in Home Assistant: the Panel has them from Sendspin.
        payload["own"] = self._is_own_player(state.entity_id)
        if state.state != "off" and not payload["own"]:
            payload["art"] = self._art_url(state)
        payload["track"] = str(attrs.get("media_title") or "")
        payload["artist"] = str(attrs.get("media_artist") or "")
        if (
            state.state != "off"
            and (volume := self._number(attrs.get("volume_level"))) is not None
            and _supports(state, MEDIA_VOLUME_SET)
        ):
            payload["setpoint"] = f"{round(volume * 100)}"
            payload["unit"] = "%"
            payload["range_max"] = 100.0
        if (duration := self._media_duration(state)) is not None:
            payload["duration"] = duration
            payload["position"] = self._media_position(state, duration)
            payload["seekable"] = _supports(state, MEDIA_SEEK)
        buttons = self._media_buttons(state)
        payload["modes"] = [label for label, _ in buttons]
        payload["mode_index"] = next((i for i, (label, _) in enumerate(buttons) if label == "Pause"), -1)

    def _list_payload(self, state: State, payload: dict) -> None:
        items = self._todo.get(state.entity_id)
        if items is None:  # the items could not be read: the entity still knows how many there are
            payload["status"] = f"{state.state} to do"
            return
        payload["status"] = f"{len(items)} to do" if items else "All done"
        payload["items"] = [summary for _, summary in items[:LIST_ITEMS]]
        if len(items) > LIST_ITEMS:
            payload["note"] = f"+{len(items) - LIST_ITEMS} more"

    async def _forecast(self, state: State) -> list[str]:
        """Daily forecast rows like "Mon  Rainy  14° / 8°": from the weather action, else the entity's attribute."""
        try:
            async with asyncio.timeout(FORECAST_TIMEOUT):  # a slow weather integration must not stall the push
                response = await self.hass.services.async_call(
                    "weather", "get_forecasts", {"entity_id": state.entity_id, "type": "daily"},
                    blocking=True, return_response=True,
                )
            days = response[state.entity_id]["forecast"]
        except (HomeAssistantError, ValueError, KeyError, TypeError, TimeoutError):
            # Entities that predate the action (or do not do daily forecasts) may still carry the attribute.
            days = state.attributes.get("forecast") or []
        rows = []
        for day in [d for d in days if isinstance(d, dict)][:MAX_FORECAST_DAYS]:
            when = dt_util.parse_datetime(str(day.get("datetime", "")))
            high, low = self._number(day.get("temperature")), self._number(day.get("templow"))
            parts = [
                dt_util.as_local(when).strftime("%a") if when else "",
                _condition_name(str(day.get("condition") or "")),
                "" if high is None else f"{round(high)}°" + ("" if low is None else f" / {round(low)}°"),
            ]
            rows.append("  ".join(p for p in parts if p))
        return rows

    def _is_own_player(self, entity_id: str) -> bool:
        """Whether this is the media player of the Panel's own ESPHome device."""
        entry = er.async_get(self.hass).async_get(entity_id)
        if entry is None or entry.platform != "esphome" or entry.device_id is None:
            return False
        device = dr.async_get(self.hass).async_get(entry.device_id)
        return device is not None and device.name is not None and device.name.replace("-", "_") == self.node

    def _media_duration(self, state: State) -> float | None:
        """The track's length in seconds, or None when the bar cannot be drawn (no length or no position)."""
        duration = self._number(state.attributes.get("media_duration"))
        if not duration or duration <= 0 or self._number(state.attributes.get("media_position")) is None:
            return None
        return duration

    def _media_position(self, state: State, duration: float) -> float:
        """Where the track is now: a playing track has moved on since the position was last reported."""
        attrs = state.attributes
        position = self._number(attrs.get("media_position")) or 0.0
        updated = attrs.get("media_position_updated_at")
        if state.state == "playing" and updated is not None:
            position += max((dt_util.utcnow() - updated).total_seconds(), 0.0)
        return round(min(max(position, 0.0), duration), 1)

    def _art_url(self, state: State) -> str:
        """Where the Panel can fetch the album art from; empty when there is none to fetch.

        The proxy path in `entity_picture_local` carries its own access token, so the Panel needs no
        login. A path alone is no use to the Panel: it gets the internal URL in front.
        """
        picture = state.attributes.get("entity_picture_local") or state.attributes.get("entity_picture")
        if not picture:
            return ""
        if picture.startswith(("http://", "https://")):
            return picture
        try:
            return get_url(self.hass, allow_external=False, prefer_external=False) + picture
        except NoURLAvailableError:
            _LOGGER.debug("No internal URL set: the Panel cannot fetch album art")
            return ""

    @staticmethod
    def _media_buttons(state: State) -> list[tuple[str, str]]:
        """The (label, media_player service) buttons this player supports right now."""
        if state.state == "off":
            return [("Turn on", "turn_on")] if _supports(state, MEDIA_TURN_ON) else []
        play = (
            ("Pause", "media_pause", MEDIA_PAUSE)
            if state.state == "playing"
            else ("Play", "media_play", MEDIA_PLAY)
        )
        return [
            (label, service)
            for label, service, flag in (
                ("Prev", "media_previous_track", MEDIA_PREVIOUS),
                play,
                ("Next", "media_next_track", MEDIA_NEXT),
            )
            if _supports(state, flag)
        ]

    def _climate_payload(self, state: State, payload: dict) -> None:
        attrs = state.attributes
        if (target := self._number(attrs.get("temperature"))) is not None:
            payload["setpoint"] = _temp(target)
            payload["unit"] = self.hass.config.units.temperature_unit
        low, high, step = self._range(state)
        payload["range_min"], payload["range_max"], payload["step"] = low, high, step
        if (now := self._number(attrs.get("current_temperature"))) is not None:
            payload["note"] = f"Now {_temp(now)}°"
            payload["current"] = now
            payload["has_current"] = True
        if action := attrs.get("hvac_action"):
            payload["status"] = _mode_name(str(action))
            payload["active"] = action == "heating"
        elif state.state == "heat":
            # The entity does not say what it is doing: heating is a fair guess while the room is below the setpoint.
            target = self._number(attrs.get("temperature"))
            payload["active"] = target is not None and now is not None and now < target
        modes = self._hvac_modes(state)
        payload["modes"] = [_mode_name(m) for m in modes]
        payload["mode_index"] = modes.index(state.state) if state.state in modes else -1

    @staticmethod
    def _number(value) -> float | None:
        try:
            return None if value is None else float(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _hvac_modes(state: State) -> list[str]:
        return [str(m) for m in (state.attributes.get("hvac_modes") or [])][:MAX_MODES]

    def _dashboards_payload(self) -> dict:
        """The Dashboard list for the Dashboard bar, which one the Panel is showing, and whether it is Pinned."""
        return {"names": [d[CONF_NAME] for d in self.dashboards], "current": self.current, "pinned": self.pinned}

    # --- Rooms (ticket 12) ---------------------------------------------------------------------------

    def _room_name(self) -> str | None:
        """The detected Room's name, or None when there is no source or it cannot say where the Panel is."""
        state = self.hass.states.get(self.room_entity) if self.room_entity else None
        if state is None or state.state.strip().lower() in NO_ROOM_STATES:
            return None
        return state.state

    def _room_area_id(self) -> str | None:
        """The Home Assistant area of the detected Room: the source's `area_id` if it says, else by name."""
        name = self._room_name()
        if name is None:
            return None
        state = self.hass.states.get(self.room_entity)  # exists: _room_name just found it
        if area_id := state.attributes.get("area_id"):
            return str(area_id)
        wanted = name.strip().casefold()
        return next((a.id for a in ar.async_get(self.hass).async_list_areas() if a.name.casefold() == wanted), None)

    def _target_dashboard(self) -> int:
        """The Dashboard for the detected Room; Home (0) when there is none or none is linked to it."""
        area_id = self._room_area_id()
        if area_id is None:
            return 0
        return next((i for i, d in enumerate(self.dashboards) if i > 0 and d.get(CONF_ROOM) == area_id), 0)

    @callback
    def _cancel_switch(self) -> None:
        if self._switch_timer:
            self._switch_timer()
            self._switch_timer = None

    @callback
    def _arm_switch(self) -> None:
        """(Re)start the wait, in which the Panel must go untouched, before switching to the Room's Dashboard."""
        self._cancel_switch()
        if not self.pinned and self._target_dashboard() != self.current:
            self._switch_timer = async_call_later(self.hass, ROOM_SWITCH_DELAY, self._switch_to_room)

    @callback
    def _switch_to_room(self, _now) -> None:
        self._switch_timer = None
        target = self._target_dashboard()
        if self.pinned or target == self.current:
            return
        self.current = target
        self.detail = None  # the Detail view belongs to the Dashboard being left
        self.detail_nickname = None
        self._requested_setpoint = None
        self._schedule_push()

    @callback
    def _touched(self) -> None:
        """Any touch restarts a pending switch: the Dashboard never changes under the user's finger."""
        if self._switch_timer:
            self._arm_switch()

    async def _on_room_change(self, event: Event) -> None:
        self._schedule_push()  # the Status bar names the Room at once
        self._arm_switch()

    async def _on_touch(self, event: Event) -> None:
        self._touched()

    async def _on_pin(self, event: Event) -> None:
        """The pin icon toggles: Pinned holds the Dashboard through a change of Room."""
        self.pinned = not self.pinned
        if self.pinned:
            self._cancel_switch()
        self._schedule_push()

    def _status_payload(self) -> dict:
        """Status bar values the Panel cannot know itself (it reads time and Wi-Fi locally)."""
        condition = temperature = ""
        state = self.hass.states.get(self.weather) if self.weather else None
        if state is not None and state.state not in ("unavailable", "unknown"):
            condition = state.state  # the Panel maps this to an icon
            if (temp := state.attributes.get("temperature")) is not None:
                try:
                    temperature = f"{round(float(temp))}°"
                except (TypeError, ValueError, OverflowError):
                    pass
        return {"room": self._room_name() or HOME_NAME, "condition": condition, "temperature": temperature}

    def _tile_payload(self, number: int, entity_id: str | None) -> dict:
        """What the Panel is told about a Tile; the icon (ticket 32) and colour (ticket 31) are added to its content here.

        `colour` is the name chosen ("" for none) and `fill` says whether to draw it filled: while on for a switchable
        Tile, always for a never-on one, never while unavailable. The Panel draws what it is told.
        """
        payload = {**self._tile_content(number, entity_id), "icon": self._tile_icon(number, entity_id)}
        colour = colour_of(self.dashboards[self.current], number - 1) if entity_id else None
        if colour is None:
            return {**payload, "colour": "", "fill": False}
        return {**payload, "colour": colour, "fill": payload["is_on"] or self._never_on(entity_id)}

    def _tile_icon(self, number: int, entity_id: str | None) -> str:
        """The icon name the Tile shows (ticket 32): the chosen one, else the entity's own if drawable, else its kind's."""
        if entity_id is None:
            return ""
        chosen = icon_of(self.dashboards[self.current], number - 1)
        if entity_id == TIMER_TILE:
            return resolve_icon(chosen, "timer")
        state = self.hass.states.get(entity_id)
        own = state.attributes.get("icon") if state else None
        return resolve_icon(chosen, entity_id.split(".", 1)[0], own)

    def _never_on(self, entity_id: str) -> bool:
        """Whether a Tile has no on state, so its colour fills it always (unless the entity is unavailable)."""
        if entity_id != TIMER_TILE:
            state = self.hass.states.get(entity_id)
            domain = entity_id.split(".", 1)[0]
            if domain not in (*SENSOR_DOMAINS, *RUN_DOMAINS, *LIST_DOMAINS, "weather"):
                return False
            # The Tile says "Unavailable" for unavailable and unknown, so it is not filled then; a scene or script
            # is unknown until first used and is not dead.
            dead = ("unavailable",) if domain in RUN_DOMAINS else ("unavailable", "unknown")
            if state is None or state.state in dead:
                return False
        return True

    def _tile_content(self, number: int, entity_id: str | None) -> dict:
        if entity_id is None:
            return {"index": number, "label": "Not set", "value": "", "is_on": False}
        nickname = nickname_of(self.dashboards[self.current], number - 1)
        if entity_id == TIMER_TILE:
            # The Panel draws the countdowns itself, from the voice pipeline's timer events.
            return {"index": number, "label": nickname or "Timers", "value": "", "is_on": False}
        state: State | None = self.hass.states.get(entity_id)
        if state is None or state.state in ("unavailable", "unknown"):
            value, is_on = "Unavailable", False
        elif (domain := entity_id.split(".", 1)[0]) in SENSOR_DOMAINS:
            is_on = False
            unit = state.attributes.get("unit_of_measurement")
            value = f"{state.state} {unit}" if unit else state.state
        elif domain in LIST_DOMAINS:
            is_on = False
            items = self._todo.get(entity_id)
            if items is None:
                value = f"{state.state} to do"
            else:
                lines = [summary for _, summary in items[:TILE_ITEMS]] or ["All done"]
                if len(items) > TILE_ITEMS:
                    lines.append(f"+{len(items) - TILE_ITEMS} more")
                value = "\n".join(lines)
        elif domain == "weather":
            is_on = False
            value = _condition_name(state.state)
            if (temp := self._number(state.attributes.get("temperature"))) is not None:
                value = f"{value} {round(temp)}°"
        elif domain in DETAIL_DOMAINS:
            is_on = state.state != "off"
            value = _mode_name(state.state)
            target = self._number(state.attributes.get("temperature")) if domain == "climate" else None
            if is_on and target is not None:
                value = f"{value} {_temp(target)}°"
        elif domain in RUN_DOMAINS:
            is_on, value = False, domain.capitalize()
        else:
            is_on = state.state == "on"
            value = "On" if is_on else "Off"
        return {
            "index": number,
            "label": nickname or (state.name if state else entity_id),
            "value": value,
            "is_on": is_on,
        }

    async def _call(self, action: str, data: dict) -> bool:
        """Call one of the Panel's actions; False if it is not available (Panel offline)."""
        self._seq += 1
        self._pending.add(self._seq)
        try:
            await self.hass.services.async_call(
                "esphome",
                f"{self.node}_{action}",
                {**data, "seq": self._seq},
                blocking=True,
            )
        except ServiceNotFound:
            self._pending.discard(self._seq)
            return False
        except HomeAssistantError as err:
            _LOGGER.warning("Calling %s on %s failed: %s", action, self.node, err)
        return True

    async def _on_service_registered(self, event: Event) -> None:
        if (
            event.data.get("domain") == "esphome"
            and event.data.get("service")
            in (self._set_tile_service, self._set_layout_service)
        ):
            self._schedule_push()

    async def _on_status_service_registered(self, event: Event) -> None:
        """set_status / set_dashboards may register after the first push ran: send each alone."""
        if event.data.get("domain") != "esphome":
            return
        service = event.data.get("service")
        if service == f"{self.node}_set_status":
            await self._call("set_status", self._status_payload())
        elif service == f"{self.node}_set_dashboards":
            await self._call("set_dashboards", self._dashboards_payload())
        elif service == f"{self.node}_set_timer_tile":
            await self._call("set_timer_tile", {"index": self._timer_tile_number()})
        elif service == f"{self.node}_set_detail":
            await self._refresh_todo()
            await self._call("set_detail", await self._detail_payload())

    async def _on_needs_state(self, event: Event) -> None:
        if self._push_task is None or self._push_task.done():
            self._schedule_push()

    async def _on_state_change(self, event: Event) -> None:
        # Only what is on screen matters; other Dashboards are pushed fresh when reached.
        if event.data["entity_id"] == self.detail:
            self._requested_setpoint = None
        if event.data["entity_id"] in (*self.tiles, self.weather, self.detail):
            self._schedule_push()

    async def _on_swipe(self, event: Event) -> None:
        """Swipe left shows the next Dashboard, right the previous; the ends do not wrap."""
        self._touched()
        step = {"left": 1, "right": -1}.get(event.data.get("direction"))
        if step is None or self.detail:  # a Detail view covers the Dashboard
            return
        target = self.current + step
        if 0 <= target < len(self.dashboards):
            self.current = target
            self._schedule_push()

    async def _on_ack(self, event: Event) -> None:
        try:
            seq = int(event.data["seq"])
        except (KeyError, ValueError):
            return
        self.last_acked_seq = max(self.last_acked_seq, seq)
        self._pending.discard(seq)
        self._ack_event.set()

    async def _on_tap(self, event: Event) -> None:
        self._touched()
        try:
            tile = int(event.data["tile"])
        except (KeyError, ValueError):
            return
        # A tap made just before a swipe took effect belongs to the Dashboard the user saw.
        if str(event.data.get("dashboard", self.current)) != str(self.current):
            return
        if self.detail or not 1 <= tile <= len(self.tiles) or not (entity_id := self.tiles[tile - 1]):
            return
        if entity_id == TIMER_TILE:
            return
        domain = entity_id.split(".", 1)[0]
        if domain in SENSOR_DOMAINS:
            return
        if domain in DETAIL_DOMAINS:
            self.detail = entity_id
            self.detail_nickname = nickname_of(self.dashboards[self.current], tile - 1)
            self._requested_setpoint = None  # a fresh view builds on what the entity reports
            self._schedule_push()
            return
        service = "turn_on" if domain in RUN_DOMAINS else "toggle"
        await self.hass.services.async_call(
            domain, service, {"entity_id": entity_id}, blocking=False
        )

    async def _on_detail(self, event: Event) -> None:
        """A control in the open Detail view: back, setpoint up/down, or a mode button."""
        self._touched()
        if self.detail is None:
            return
        action = event.data.get("action")
        if action == "back":
            self.detail = None
            self.detail_nickname = None
            self._requested_setpoint = None
            self._schedule_push()
            return
        state = self.hass.states.get(self.detail)
        if state is None or state.state in ("unavailable", "unknown"):
            return
        domain = self.detail.split(".", 1)[0]
        if action == "tick" and domain in LIST_DOMAINS:
            await self._tick(state, event.data.get("index"))
        elif action in ("up", "down"):
            await self._step_setpoint(state, 1 if action == "up" else -1)
        elif action == "seek" and domain == "media_player":
            await self._seek(state, self._number(event.data.get("value")))
        elif action == "set":
            await self._set_setpoint(state, self._number(event.data.get("value")))
        elif action == "mode":
            try:
                index = int(event.data["index"])
            except (KeyError, ValueError):
                return
            if domain == "climate":
                modes = self._hvac_modes(state)
                if not 0 <= index < len(modes):
                    return
                await self.hass.services.async_call(
                    "climate", "set_hvac_mode",
                    {"entity_id": self.detail, "hvac_mode": modes[index]}, blocking=False,
                )
                return
            buttons = self._media_buttons(state)
            if 0 <= index < len(buttons):
                await self.hass.services.async_call(
                    domain, buttons[index][1], {"entity_id": self.detail}, blocking=False
                )

    async def _tick(self, state: State, index) -> None:
        """Mark the item the Panel showed at row `index` as done; the list's state change refreshes the Panel."""
        try:
            uid = (self._todo.get(state.entity_id) or [])[int(index)][0] if int(index) >= 0 else None
        except (TypeError, ValueError, IndexError):
            return
        if uid is None:
            return
        try:
            await self.hass.services.async_call(
                "todo", "update_item", {"entity_id": state.entity_id, "item": uid, "status": "completed"},
                blocking=True,
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not tick an item on %s: %s", state.entity_id, err)
            self._schedule_push()  # put back what the Panel shows

    async def _seek(self, state: State, value: float | None) -> None:
        """Move the track to `value` seconds, held within the track; ignored if the player cannot seek."""
        duration = self._media_duration(state)
        if value is None or duration is None or not _supports(state, MEDIA_SEEK):
            return
        await self.hass.services.async_call(
            "media_player", "media_seek",
            {"entity_id": state.entity_id, "seek_position": min(max(value, 0.0), duration)},
            blocking=False,
        )

    def _range(self, state: State) -> tuple[float, float, float]:
        """The setpoint's (min, max, step), with defaults for entities that do not say."""
        fahrenheit = self.hass.config.units.temperature_unit == "°F"
        low = self._number(state.attributes.get("min_temp"))
        high = self._number(state.attributes.get("max_temp"))
        step = self._number(state.attributes.get("target_temp_step")) or (1.0 if fahrenheit else 0.5)
        return (
            low if low is not None else (45.0 if fahrenheit else 7.0),
            high if high is not None else (95.0 if fahrenheit else 35.0),
            step,
        )

    async def _step_setpoint(self, state: State, direction: int) -> None:
        if state.entity_id.startswith("media_player."):
            volume = self._number(state.attributes.get("volume_level"))
            target, step = (None if volume is None else volume * 100), VOLUME_STEP
        elif state.entity_id.startswith("climate."):
            target, step = self._number(state.attributes.get("temperature")), self._range(state)[2]
        else:
            return
        if target is None:
            return
        if self._requested_setpoint is not None:
            target = self._requested_setpoint
        await self._set_setpoint(state, target + direction * step)

    async def _set_setpoint(self, state: State, value: float | None) -> None:
        """Send a setpoint (a temperature or a volume), snapped and held within range."""
        if value is None:
            return
        if state.entity_id.startswith("media_player."):
            new = min(max(round(value), 0), 100)
            domain, service, data = "media_player", "volume_set", {"volume_level": new / 100}
        else:
            low, high, step = self._range(state)
            new = min(max(round(round((value - low) / step) * step + low, 2), low), high)
            domain, service, data = "climate", "set_temperature", {"temperature": new}
        self._requested_setpoint = new
        await self.hass.services.async_call(
            domain, service, {"entity_id": state.entity_id, **data}, blocking=False
        )
