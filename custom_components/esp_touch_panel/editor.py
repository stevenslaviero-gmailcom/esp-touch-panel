"""The Touch Panel Editor (ADR 0008): a sidebar page and the websocket commands it uses.

The page is one plain JavaScript file (`frontend/touch-panel-editor.js`, no build step). Every rule (limits, Layout
validity, refusals) lives here, behind the commands; the page only draws what it is sent and shows the errors it gets
back against the field. Saving writes the same stored options the options flow did; the Panel is pushed the Dashboard
only because the saved options reload the entry, so a refused save changes nothing.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.components import panel_custom, websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback

from .colours import COLOUR_NAMES, TILE_COLOURS
from .const import (
    CONF_COLOUR,
    CONF_DASHBOARDS,
    CONF_ICON,
    CONF_NICKNAME,
    CONF_ROOM,
    CONF_TILE_OPTIONS,
    CONF_TILES,
    DOMAIN,
    TIMER_TILE,
)
from .icons import ICON_NAMES
from .layout import (
    NICKNAME_MAX,
    PRESETS,
    TILE_DOMAINS,
    colour_of,
    dashboards_from_entry,
    entity_supported,
    icon_of,
    nickname_of,
    validate,
)

_LOGGER = logging.getLogger(__name__)

PANEL_URL = "touch-panel-editor"
PANEL_ELEMENT = "esp-touch-panel-editor"
MODULE_URL = f"/{DOMAIN}_static/touch-panel-editor.js"
FRONTEND_FILE = Path(__file__).parent / "frontend" / "touch-panel-editor.js"

TILE_FIELDS = vol.Schema(
    {
        vol.Optional("entity"): vol.Any(str, None),
        vol.Optional("nickname"): vol.Any(str, None),
        vol.Optional("colour"): vol.Any(str, None),
        vol.Optional("icon"): vol.Any(str, None),
    }
)


async def async_setup_editor(hass: HomeAssistant) -> None:
    """Register the websocket commands, and the sidebar page where Home Assistant's frontend is running."""
    websocket_api.async_register_command(hass, ws_get)
    websocket_api.async_register_command(hass, ws_save_dashboard)
    if "frontend" not in hass.config.components or hass.http is None:
        _LOGGER.debug("No frontend: the Touch Panel Editor page is not registered")
        return
    from homeassistant.components.http import StaticPathConfig
    from homeassistant.loader import async_get_integration

    integration = await async_get_integration(hass, DOMAIN)  # its version in the URL, so a new page is never served from cache

    await hass.http.async_register_static_paths([StaticPathConfig(MODULE_URL, str(FRONTEND_FILE), cache_headers=False)])
    await panel_custom.async_register_panel(
        hass,
        webcomponent_name=PANEL_ELEMENT,
        frontend_url_path=PANEL_URL,
        module_url=f"{MODULE_URL}?v={integration.version}",
        sidebar_title="Touch Panel Editor",
        sidebar_icon="mdi:tablet-dashboard",
        require_admin=True,
    )


def _entry(hass: HomeAssistant, entry_id: str | None) -> ConfigEntry | None:
    entries = hass.config_entries.async_entries(DOMAIN)
    if entry_id:
        return next((e for e in entries if e.entry_id == entry_id), None)
    return entries[0] if entries else None


def _timer_position(dashboard: dict[str, Any]) -> int:
    tiles = dashboard[CONF_TILES]
    return tiles.index(TIMER_TILE) + 1 if TIMER_TILE in tiles else 0


def _read_dashboard(dashboard: dict[str, Any]) -> dict[str, Any]:
    tiles = []
    for position, entity in enumerate(dashboard[CONF_TILES]):
        tiles.append(
            {
                "entity": None if entity == TIMER_TILE else entity,
                "nickname": nickname_of(dashboard, position),
                "colour": colour_of(dashboard, position),
                "icon": icon_of(dashboard, position),
            }
        )
    return {
        "name": dashboard["name"],
        "layout": dashboard["layout"],
        "room": dashboard.get(CONF_ROOM),
        "tiles": tiles,
        "timer_tile": _timer_position(dashboard),
    }


def _choices() -> dict[str, Any]:
    return {
        "nickname_max": NICKNAME_MAX,
        "colours": [
            {"name": name, "fill": f"#{fill:06x}", "text": f"#{text:06x}"} for name, fill, text in TILE_COLOURS
        ],
        "icons": [{"name": name, "icon": f"mdi:{name}"} for name in ICON_NAMES],
        "layouts": {name: len(rects) for name, rects in PRESETS.items()},
        "tile_domains": list(TILE_DOMAINS),
    }


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/editor/get", vol.Optional("entry_id"): str})
@websocket_api.require_admin
@callback
def ws_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """The Dashboards with their Tiles, and the choices the form needs."""
    if (entry := _entry(hass, msg.get("entry_id"))) is None:
        connection.send_error(msg["id"], "not_found", "No Panel is set up")
        return
    dashboards = dashboards_from_entry(entry.data, entry.options)
    connection.send_result(
        msg["id"],
        {
            "entry_id": entry.entry_id,
            "title": entry.title,
            "dashboards": [_read_dashboard(d) for d in dashboards],
            "choices": _choices(),
        },
    )


def check_tiles(tiles: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Clean the Tiles as sent (trimmed Nicknames, blanks as None) and return them with the errors by field."""
    errors: dict[str, str] = {}
    cleaned = []
    for position, tile in enumerate(tiles):
        entity = (tile.get("entity") or "").strip() or None
        nickname = (tile.get("nickname") or "").strip() or None
        colour = tile.get("colour") or None
        icon = tile.get("icon") or None
        key = f"tiles.{position}"
        if entity and not entity_supported(entity):
            errors[f"{key}.entity"] = "unsupported_entity"
        if nickname and len(nickname) > NICKNAME_MAX:
            errors[f"{key}.nickname"] = "nickname_too_long"
        if colour and colour not in COLOUR_NAMES:
            errors[f"{key}.colour"] = "unknown_colour"
        if icon and icon not in ICON_NAMES:
            errors[f"{key}.icon"] = "unknown_icon"
        cleaned.append({"entity": entity, "nickname": nickname, "colour": colour, "icon": icon})
    return cleaned, errors


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/editor/save_dashboard",
        vol.Optional("entry_id"): str,
        vol.Required("index"): int,
        vol.Required("tiles"): [TILE_FIELDS],
        vol.Optional("timer_tile", default=0): int,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save_dashboard(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Save the Tiles of one Dashboard, or answer with the errors by field and change nothing."""
    if (entry := _entry(hass, msg.get("entry_id"))) is None:
        connection.send_error(msg["id"], "not_found", "No Panel is set up")
        return
    dashboards = dashboards_from_entry(entry.data, entry.options)
    index = msg["index"]
    if not 0 <= index < len(dashboards):
        connection.send_result(msg["id"], {"saved": False, "errors": {"base": "unknown_dashboard"}})
        return
    layout = dashboards[index]["layout"]
    tiles, errors = check_tiles(msg["tiles"])
    entities = [t["entity"] for t in tiles]
    timer = msg["timer_tile"]
    if 1 <= timer <= len(entities):
        entities[timer - 1] = TIMER_TILE  # the Timer tile replaces any entity chosen for its Tile
    if not errors and (error := validate(layout, entities)):
        errors["base"] = error
    if errors:
        connection.send_result(msg["id"], {"saved": False, "errors": errors})
        return
    dashboard = {**dashboards[index], CONF_TILES: entities}
    dashboard.pop(CONF_TILE_OPTIONS, None)
    options = [
        {
            key: value
            for key, value in ((CONF_NICKNAME, t["nickname"]), (CONF_COLOUR, t["colour"]), (CONF_ICON, t["icon"]))
            if value
        }
        if entity
        else None
        for t, entity in zip(tiles, entities)
    ]
    if any(options):
        dashboard[CONF_TILE_OPTIONS] = [o or None for o in options]
    updated = list(dashboards)
    updated[index] = dashboard  # the others are as stored: one with no Tile set (just added) must not block this save
    # Answer once the options are stored. The reload this triggers pushes to the Panel in a background task that
    # retries until the Panel acks, so waiting for it would hold the Editor's reply for as long as the Panel is slow.
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_DASHBOARDS: updated})
    connection.send_result(msg["id"], {"saved": True, "errors": {}})
