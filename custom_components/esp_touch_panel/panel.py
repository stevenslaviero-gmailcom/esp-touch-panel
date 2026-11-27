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

from .const import CONF_ENTITY_ID, CONF_PANEL_NAME

_LOGGER = logging.getLogger(__name__)

ACK_TIMEOUT = 2.0  # seconds to wait for the Panel to ack a push before resending
MAX_ATTEMPTS = 5
TILE_NUMBER = 1  # Tiles are numbered from 1, matching the firmware


class PanelController:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entity_id: str = entry.data[CONF_ENTITY_ID]
        self.node: str = entry.data[CONF_PANEL_NAME].replace("-", "_")
        self._seq = 0
        self.last_acked_seq = 0
        self._unsubs: list[Callable[[], None]] = []
        self._push_task: asyncio.Task | None = None
        self._ack_event = asyncio.Event()

    @callback
    def start(self) -> None:
        bus = self.hass.bus
        self._unsubs = [
            # The ESPHome integration registers the Panel's actions as services each time it
            # connects (after subscribing, so the Panel's events are no longer dropped).
            # That registration is the reliable "Panel is ready" signal; the firmware's own
            # connected event is dropped by ESPHome before the subscription exists.
            bus.async_listen(EVENT_SERVICE_REGISTERED, self._on_service_registered),
            # The Panel asks for state every few seconds until it has some (see firmware).
            bus.async_listen(f"esphome.{self.node}_needs_state", self._on_needs_state),
            bus.async_listen(f"esphome.{self.node}_ack", self._on_ack),
            bus.async_listen(f"esphome.{self.node}_tap", self._on_tap),
            async_track_state_change_event(
                self.hass, [self.entity_id], self._on_state_change
            ),
        ]
        if self.hass.services.has_service("esphome", self._set_tile_service):
            self._schedule_push()

    @property
    def _set_tile_service(self) -> str:
        return f"{self.node}_set_tile"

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
            self._ack_event.clear()
            if not await self._push_tile():
                return  # Panel offline: the next connect resends everything
            try:
                async with asyncio.timeout(ACK_TIMEOUT):
                    await self._ack_event.wait()
                return
            except TimeoutError:
                _LOGGER.debug("No ack from %s for push (attempt %d)", self.node, attempt)
        _LOGGER.warning("Panel %s never acked the Tile push", self.node)

    async def _push_tile(self) -> bool:
        """Push Tile 1; False if the Panel's action is not available (Panel offline)."""
        state: State | None = self.hass.states.get(self.entity_id)
        is_on = state is not None and state.state == "on"
        if state is None or state.state in ("unavailable", "unknown"):
            value = "Unavailable"
        else:
            value = "On" if is_on else "Off"
        self._seq += 1
        try:
            await self.hass.services.async_call(
                "esphome",
                self._set_tile_service,
                {
                    "index": TILE_NUMBER,
                    "label": (state.name if state else self.entity_id),
                    "value": value,
                    "is_on": is_on,
                    "seq": self._seq,
                },
                blocking=True,
            )
        except HomeAssistantError as err:
            if not isinstance(err, ServiceNotFound):
                _LOGGER.warning("Pushing a Tile to %s failed: %s", self.node, err)
                return True  # service exists; let the ack timeout drive a retry
        return True

    async def _on_service_registered(self, event: Event) -> None:
        if (
            event.data.get("domain") == "esphome"
            and event.data.get("service") == self._set_tile_service
        ):
            self._schedule_push()

    async def _on_needs_state(self, event: Event) -> None:
        if self._push_task is None or self._push_task.done():
            self._schedule_push()

    async def _on_state_change(self, event: Event) -> None:
        self._schedule_push()

    async def _on_ack(self, event: Event) -> None:
        try:
            seq = int(event.data["seq"])
        except (KeyError, ValueError):
            return
        self.last_acked_seq = max(self.last_acked_seq, seq)
        if seq >= self._seq:
            self._ack_event.set()

    async def _on_tap(self, event: Event) -> None:
        try:
            tile = int(event.data["tile"])
        except (KeyError, ValueError):
            return
        if tile != TILE_NUMBER:
            return
        domain = self.entity_id.split(".", 1)[0]
        await self.hass.services.async_call(
            domain, "toggle", {"entity_id": self.entity_id}, blocking=False
        )
