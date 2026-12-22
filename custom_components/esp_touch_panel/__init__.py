"""The ESP Touch Panel integration.

Per ADR 0001 the integration owns what the Panel shows: it pushes compact Tile
state to the Panel (ESPHome user-defined actions, exposed by the ESPHome
integration as `esphome.<node>_<action>` services) and turns the Panel's tap
events into service calls. The Panel never learns entity IDs.
"""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr

from homeassistant.helpers.typing import ConfigType

from .const import CONF_PANEL_NAME, DOMAIN
from .editor import async_setup_editor
from .panel import PanelController
from .sentences import async_install_sentences, async_remove_sentences
from .voice_list import async_apply_voice_list, async_release_voice_list

PLATFORMS: list[str] = []
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    await async_setup_editor(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.data[CONF_PANEL_NAME])},
        name=entry.title,
        manufacturer="ESP Touch Panel",
        model="Waveshare ESP32-S3 Touch AMOLED 2.16",
    )
    _LOGGER.info("ESP Touch Panel integration %s", await _version(hass))
    await async_install_sentences(hass)
    await async_apply_voice_list(hass, entry)
    controller = PanelController(hass, entry)
    controller.start()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = controller
    entry.async_on_unload(controller.stop)
    # Editing the Layout or Tile entities reloads the entry, which pushes the new Layout.
    entry.async_on_unload(entry.add_update_listener(_reload_on_update))
    return True


async def _reload_on_update(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data[DOMAIN].pop(entry.entry_id, None)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Deleting the Panel takes back the alias and exposure the integration added, and with the last Panel the sentence files."""
    await async_release_voice_list(hass, entry)
    if not any(e.entry_id != entry.entry_id for e in hass.config_entries.async_entries(DOMAIN)):
        await async_remove_sentences(hass)


async def _version(hass: HomeAssistant) -> str:
    from homeassistant.loader import async_get_integration

    return str((await async_get_integration(hass, DOMAIN)).version)
