"""The Voice list (ADR 0007): one to-do entity that answers to the spoken word "list".

The integration gives the chosen entity the Assist alias "list" and the Assist exposure, keeping everything already
there. It records, per entity, exactly what it added so that removal can be exact. Applying is idempotent: it works
out the wanted state and edits only the difference.
"""

from __future__ import annotations

import logging
from typing import Any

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


def _store(hass: HomeAssistant) -> Store[dict[str, dict[str, Any]]]:
    return Store(hass, STORE_VERSION, f"{DOMAIN}.voice_list")


def _carries_alias(registry_entry: er.RegistryEntry) -> bool:
    """Whether the entity has the alias "list". Newer Home Assistant keeps a non-text marker among the aliases: skip it."""
    return any(isinstance(a, str) and a.casefold() == VOICE_LIST_ALIAS for a in registry_entry.aliases)


def _is_ours(hass: HomeAssistant, entry: ConfigEntry, entity_id: str, record: dict[str, Any]) -> bool:
    """Whether the record was made for this entry. One from before entries were noted (0.17.x) is this entry's
    unless another Panel is set to that same list."""
    if "entry" in record:
        return record["entry"] == entry.entry_id
    return not any(
        other.entry_id != entry.entry_id and other.options.get(CONF_VOICE_LIST) == entity_id
        for other in hass.config_entries.async_entries(DOMAIN)
    )


async def async_find_voice_list_clash(
    hass: HomeAssistant, entry: ConfigEntry, entity_id: str
) -> tuple[str, str] | None:
    """Why choosing `entity_id` for this entry must be refused, as (error key, entity to name), or None.

    The alias "list" is global to the home: another Panel on a different list, or another entity that carries the alias
    without the integration having added it, is in the way. The list this entry already holds never clashes.
    """
    for other in hass.config_entries.async_entries(DOMAIN):
        chosen = other.options.get(CONF_VOICE_LIST)
        if other.entry_id != entry.entry_id and chosen and chosen != entity_id:
            return "other_panel", chosen
    added = await _store(hass).async_load() or {}
    for registry_entry in er.async_get(hass).entities.values():
        if registry_entry.entity_id == entity_id:
            continue
        if _carries_alias(registry_entry) and not added.get(registry_entry.entity_id, {}).get("alias"):
            return "alias_taken", registry_entry.entity_id
    return None


async def async_release_voice_list(hass: HomeAssistant, entry: ConfigEntry, keep: str | None = None) -> None:
    """Take back what the integration added for this entry, except on `keep`. The owner's own settings stay."""
    store = _store(hass)
    added = await store.async_load() or {}
    registry = er.async_get(hass)
    changed = False
    for entity_id, record in list(added.items()):
        if entity_id == keep or not _is_ours(hass, entry, entity_id, record):
            continue
        # An entity that has vanished from the registry has nothing left to take back from.
        if (registry_entry := registry.async_get(entity_id)) is not None:
            if record.get("alias"):
                remaining = {a for a in registry_entry.aliases if a != VOICE_LIST_ALIAS}
                if remaining != set(registry_entry.aliases):
                    registry.async_update_entity(entity_id, aliases=remaining)
            if record.get("exposure"):
                async_expose_entity(hass, ASSISTANT, entity_id, False)
        del added[entity_id]
        changed = True
    if changed:
        await store.async_save(added)


async def async_apply_voice_list(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Make the entry's chosen to-do list answer to "list", releasing any list it had before. A stale choice only logs."""
    entity_id = entry.options.get(CONF_VOICE_LIST)
    await async_release_voice_list(hass, entry, keep=entity_id)
    if not entity_id:
        return
    registry = er.async_get(hass)
    if (registry_entry := registry.async_get(entity_id)) is None:
        _LOGGER.warning("Voice list %s is not in the entity registry; nothing applied to it", entity_id)
        return

    store = _store(hass)
    added = await store.async_load() or {}
    record = added.get(entity_id, {"alias": False, "exposure": False, "entry": entry.entry_id})
    record.setdefault("entry", entry.entry_id)

    # The alias: add it unless it is there; claim it only when we put it there (or did before).
    # Newer Home Assistant also keeps a non-text marker (the entity's computed name) among the aliases: leave it be.
    if not _carries_alias(registry_entry):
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
