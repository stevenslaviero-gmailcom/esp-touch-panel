"""Drives one Panel: pushes Tile state, handles taps."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_SERVICE_REGISTERED
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError, ServiceNotFound
from homeassistant.helpers.event import async_track_state_change_event

from .const import CONF_LAYOUT, CONF_NAME, CONF_PANEL_NAME, CONF_TILES, CONF_WEATHER, ROOM_PLACEHOLDER
from .layout import DETAIL_DOMAINS, PRESETS, RUN_DOMAINS, SENSOR_DOMAINS, dashboards_from_entry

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


def _temp(value: float) -> str:
    """A temperature without a pointless trailing .0."""
    return f"{round(float(value), 1):g}"


class PanelController:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.dashboards = dashboards_from_entry(entry.data, entry.options)
        self.current = 0  # index of the Dashboard the Panel shows; Home is 0
        self.detail: str | None = None  # entity whose Detail view the Panel shows, if any
        # Setpoint last requested from the Detail view, until the entity reports a new state:
        # quick taps on + / - build on it instead of repeating the same step.
        self._requested_setpoint: float | None = None
        self.weather: str | None = entry.options.get(CONF_WEATHER)
        self._entities = {e for d in self.dashboards for e in d[CONF_TILES] if e}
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
            async_track_state_change_event(
                self.hass,
                [*self._entities, *([self.weather] if self.weather else [])],
                self._on_state_change,
            ),
        ]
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
        for number, entity_id in enumerate(self.tiles, start=1):
            if not await self._call("set_tile", self._tile_payload(number, entity_id)):
                return False
        # Last: the Panel tags taps with this index, so it must not change before the Tiles do.
        await self._call("set_dashboards", self._dashboards_payload())
        # Firmware older than ticket 08 has no set_detail: its Tiles still work without one.
        await self._call("set_detail", self._detail_payload())
        return True

    def _detail_payload(self) -> dict:
        """The Detail view to show; an empty kind means the Dashboard is showing."""
        payload = {"kind": "", "title": "", "status": "", "note": "", "setpoint": "", "unit": "",
                   "range_min": 0.0, "range_max": 0.0, "step": 1.0, "current": 0.0, "has_current": False,
                   "active": False, "modes": [], "mode_index": -1}
        if self.detail is None:
            return payload
        state = self.hass.states.get(self.detail)
        payload["kind"] = "climate"
        payload["title"] = state.name if state else self.detail
        if state is None or state.state in ("unavailable", "unknown"):
            payload["status"] = "Unavailable"
            return payload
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
        return payload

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
        """The Dashboard list for the Dashboard bar, and which one the Panel is showing."""
        return {"names": [d[CONF_NAME] for d in self.dashboards], "current": self.current}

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
        return {"room": ROOM_PLACEHOLDER, "condition": condition, "temperature": temperature}

    def _tile_payload(self, number: int, entity_id: str | None) -> dict:
        if entity_id is None:
            return {"index": number, "label": "Not set", "value": "", "is_on": False}
        state: State | None = self.hass.states.get(entity_id)
        if state is None or state.state in ("unavailable", "unknown"):
            value, is_on = "Unavailable", False
        elif (domain := entity_id.split(".", 1)[0]) in SENSOR_DOMAINS:
            is_on = False
            unit = state.attributes.get("unit_of_measurement")
            value = f"{state.state} {unit}" if unit else state.state
        elif domain in DETAIL_DOMAINS:
            is_on = state.state != "off"
            value = _mode_name(state.state)
            if is_on and (target := self._number(state.attributes.get("temperature"))) is not None:
                value = f"{value} {_temp(target)}°"
        elif domain in RUN_DOMAINS:
            is_on, value = False, domain.capitalize()
        else:
            is_on = state.state == "on"
            value = "On" if is_on else "Off"
        return {
            "index": number,
            "label": state.name if state else entity_id,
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
        elif service == f"{self.node}_set_detail":
            await self._call("set_detail", self._detail_payload())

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
        try:
            tile = int(event.data["tile"])
        except (KeyError, ValueError):
            return
        # A tap made just before a swipe took effect belongs to the Dashboard the user saw.
        if str(event.data.get("dashboard", self.current)) != str(self.current):
            return
        if self.detail or not 1 <= tile <= len(self.tiles) or not (entity_id := self.tiles[tile - 1]):
            return
        domain = entity_id.split(".", 1)[0]
        if domain in SENSOR_DOMAINS:
            return
        if domain in DETAIL_DOMAINS:
            self.detail = entity_id
            self._schedule_push()
            return
        service = "turn_on" if domain in RUN_DOMAINS else "toggle"
        await self.hass.services.async_call(
            domain, service, {"entity_id": entity_id}, blocking=False
        )

    async def _on_detail(self, event: Event) -> None:
        """A control in the open Detail view: back, setpoint up/down, or a mode button."""
        if self.detail is None:
            return
        action = event.data.get("action")
        if action == "back":
            self.detail = None
            self._requested_setpoint = None
            self._schedule_push()
            return
        state = self.hass.states.get(self.detail)
        if state is None or state.state in ("unavailable", "unknown"):
            return
        if action in ("up", "down"):
            await self._step_setpoint(state, 1 if action == "up" else -1)
        elif action == "set":
            await self._set_setpoint(state, self._number(event.data.get("value")))
        elif action == "mode":
            modes = self._hvac_modes(state)
            try:
                mode = modes[int(event.data["index"])]
            except (KeyError, ValueError, IndexError):
                return
            await self.hass.services.async_call(
                "climate", "set_hvac_mode",
                {"entity_id": self.detail, "hvac_mode": mode}, blocking=False,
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
        target = self._number(state.attributes.get("temperature"))
        if target is None:
            return
        if self._requested_setpoint is not None:
            target = self._requested_setpoint
        await self._set_setpoint(state, target + direction * self._range(state)[2])

    async def _set_setpoint(self, state: State, value: float | None) -> None:
        """Send a setpoint snapped to the entity's step and held within its range."""
        if value is None:
            return
        low, high, step = self._range(state)
        new = min(max(round(round((value - low) / step) * step + low, 2), low), high)
        self._requested_setpoint = new
        await self.hass.services.async_call(
            "climate", "set_temperature",
            {"entity_id": state.entity_id, "temperature": new}, blocking=False,
        )
