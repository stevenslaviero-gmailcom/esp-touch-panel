"""Drives one Panel: pushes Tile state, handles taps."""

from __future__ import annotations

import logging
from collections.abc import Callable

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_SERVICE_REGISTERED
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.exceptions import ServiceNotFound
from homeassistant.helpers.event import async_track_state_change_event

from .const import CONF_ENTITY_ID, CONF_PANEL_NAME

_LOGGER = logging.getLogger(__name__)

TILE_NUMBER = 1  # Tiles are numbered from 1, matching the firmware


class PanelController:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entity_id: str = entry.data[CONF_ENTITY_ID]
        self.node: str = entry.data[CONF_PANEL_NAME].replace("-", "_")
        self._seq = 0
        self.last_acked_seq = 0
        self._unsubs: list[Callable[[], None]] = []

    @callback
    def start(self) -> None:
        bus = self.hass.bus
        self._unsubs = [
            # The ESPHome integration registers the Panel's actions as services each time it
            # connects (after subscribing, so the Panel's events are no longer dropped).
            # That registration is the reliable "Panel is ready" signal; the firmware's own
            # connected event is dropped by ESPHome before the subscription exists.
            bus.async_listen(EVENT_SERVICE_REGISTERED, self._on_service_registered),
            bus.async_listen(f"esphome.{self.node}_ack", self._on_ack),
            bus.async_listen(f"esphome.{self.node}_tap", self._on_tap),
            async_track_state_change_event(
                self.hass, [self.entity_id], self._on_state_change
            ),
        ]
        if self.hass.services.has_service("esphome", self._set_tile_service):
            self.hass.async_create_task(self._push_tile())

    @property
    def _set_tile_service(self) -> str:
        return f"{self.node}_set_tile"

    @callback
    def stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs = []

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
                blocking=False,
            )
        except ServiceNotFound:
            _LOGGER.debug("Panel %s is not available; will resend on connect", self.node)
            return False
        return True

    async def _on_service_registered(self, event: Event) -> None:
        if (
            event.data.get("domain") == "esphome"
            and event.data.get("service") == self._set_tile_service
        ):
            await self._push_tile()

    async def _on_state_change(self, event: Event) -> None:
        await self._push_tile()

    async def _on_ack(self, event: Event) -> None:
        self.last_acked_seq = max(self.last_acked_seq, int(event.data["seq"]))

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
