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
from .layout import PRESETS, RUN_DOMAINS, SENSOR_DOMAINS, dashboards_from_entry

_LOGGER = logging.getLogger(__name__)

ACK_TIMEOUT = 2.0  # seconds to wait for the Panel to ack a push before resending
MAX_ATTEMPTS = 5


class PanelController:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.dashboards = dashboards_from_entry(entry.data, entry.options)
        self.current = 0  # index of the Dashboard the Panel shows; Home is 0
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
        return True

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

    async def _on_needs_state(self, event: Event) -> None:
        if self._push_task is None or self._push_task.done():
            self._schedule_push()

    async def _on_state_change(self, event: Event) -> None:
        # Only what is on screen matters; other Dashboards are pushed fresh when reached.
        if event.data["entity_id"] in (*self.tiles, self.weather):
            self._schedule_push()

    async def _on_swipe(self, event: Event) -> None:
        """Swipe left shows the next Dashboard, right the previous; the ends do not wrap."""
        step = {"left": 1, "right": -1}.get(event.data.get("direction"))
        if step is None:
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
        if not 1 <= tile <= len(self.tiles) or not (entity_id := self.tiles[tile - 1]):
            return
        domain = entity_id.split(".", 1)[0]
        if domain in SENSOR_DOMAINS:
            return
        service = "turn_on" if domain in RUN_DOMAINS else "toggle"
        await self.hass.services.async_call(
            domain, service, {"entity_id": entity_id}, blocking=False
        )
