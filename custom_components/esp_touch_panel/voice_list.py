"""The Voice list (ADR 0007): one to-do entity that answers to the spoken word "list".

The integration gives the chosen entity the Assist alias "list" and the Assist exposure, keeping everything already
there. It records, per entity, exactly what it added so that removal can be exact. Applying is idempotent: it works
out the wanted state and edits only the difference.
"""

from __future__ import annotations

import logging

from homeassistant.components.homeassistant.exposed_entities import (
    async_expose_entity,
    async_get_entity_settings,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store

from .const import CONF_VOICE_LIST, DOMAIN, VOICE_LIST_ALIAS

_LOGGER = logging.getLogger(__name__)
ASSISTANT = "conversation"
STORE_VERSION = 1


def _store(hass: HomeAssistant) -> Store[dict[str, dict[str, bool]]]:
    return Store(hass, STORE_VERSION, f"{DOMAIN}.voice_list")


async def async_apply_voice_list(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Make the entry's chosen to-do list answer to "list". A stale choice only logs."""
    entity_id = entry.options.get(CONF_VOICE_LIST)
    if not entity_id:
        return
    registry = er.async_get(hass)
    if (registry_entry := registry.async_get(entity_id)) is None:
        _LOGGER.warning("Voice list %s is not in the entity registry; nothing applied to it", entity_id)
        return

    store = _store(hass)
    added = await store.async_load() or {}
    record = added.get(entity_id, {"alias": False, "exposure": False})

    # The alias: add it unless it is there; claim it only when we put it there (or did before).
    # Newer Home Assistant also keeps a non-text marker (the entity's computed name) among the aliases: leave it be.
    present = any(isinstance(a, str) and a.casefold() == VOICE_LIST_ALIAS for a in registry_entry.aliases)
    if not present:
        registry.async_update_entity(entity_id, aliases=set(registry_entry.aliases) | {VOICE_LIST_ALIAS})
        record["alias"] = True

    # The exposure: claim it only if the owner had not already exposed the entity. An exposure we recorded earlier is
    # still ours. An explicit "not exposed" cannot be told from the default Home Assistant writes when Assist asks,
    # so it does not count as the owner's choice.
    exposed = async_get_entity_settings(hass, entity_id).get(ASSISTANT, {}).get("should_expose") is True
    if not exposed:
        async_expose_entity(hass, ASSISTANT, entity_id, True)
        record["exposure"] = True

    if added.get(entity_id) != record:
        added[entity_id] = record
        await store.async_save(added)
