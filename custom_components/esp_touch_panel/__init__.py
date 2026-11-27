"""The ESP Touch Panel integration.

Per ADR 0001 the integration owns what the Panel shows: it pushes compact Tile
state to the Panel (ESPHome user-defined actions, exposed by the ESPHome
integration as `esphome.<node>_<action>` services) and turns the Panel's tap
events into service calls. The Panel never learns entity IDs.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import CONF_PANEL_NAME, DOMAIN
from .panel import PanelController

PLATFORMS: list[str] = []


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.data[CONF_PANEL_NAME])},
        name=entry.title,
        manufacturer="ESP Touch Panel",
        model="Waveshare ESP32-S3 Touch AMOLED 2.16",
    )
    controller = PanelController(hass, entry)
    controller.start()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = controller
    entry.async_on_unload(controller.stop)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data[DOMAIN].pop(entry.entry_id, None)
    return True
