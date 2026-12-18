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
from homeassistant.helpers import area_registry as ar

from .colours import COLOUR_NAMES, TILE_COLOURS
from .const import (
    CONF_COLOUR,
    CONF_DASHBOARDS,
    CONF_ICON,
    CONF_LAYOUT,
    CONF_NAME,
    CONF_NICKNAME,
    CONF_ROOM,
    CONF_ROOM_ENTITY,
    CONF_TILE_OPTIONS,
    CONF_TILES,
    CONF_VOICE_LIST,
    CONF_WEATHER,
    DOMAIN,
    TIMER_TILE,
)
from .icons import ICON_NAMES
from .layout import (
    DEFAULT_LAYOUT,
    MAX_DASHBOARDS,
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
from .voice_list import async_find_voice_list_clash

_LOGGER = logging.getLogger(__name__)

PANEL_URL = "touch-panel-editor"
PANEL_ELEMENT = "esp-touch-panel-editor"
MODULE_URL = f"/{DOMAIN}_static/touch-panel-editor.js"
FRONTEND_FILE = Path(__file__).parent / "frontend" / "touch-panel-editor.js"

LAYOUT_LABELS = {
    "four": "Four Tiles (2 × 2)",
    "side_by_side": "Two Tiles side by side",
    "stacked": "Two Tiles stacked",
    "big_left": "One large Tile on the left, two small on the right",
    "big_right": "One large Tile on the right, two small on the left",
    "big_top": "One wide Tile on top, two small below",
    "big_bottom": "One wide Tile at the bottom, two small above",
    "single": "One Tile filling the screen",
}

# The settings for the whole home, by option key: the entity domain each takes.
SETTINGS = {CONF_WEATHER: "weather", CONF_ROOM_ENTITY: "sensor", CONF_VOICE_LIST: "todo"}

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
    websocket_api.async_register_command(hass, ws_save_settings)
    for command in (ws_add_dashboard, ws_update_dashboard, ws_move_dashboard, ws_remove_dashboard):
        websocket_api.async_register_command(hass, command)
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


def _choices(hass: HomeAssistant) -> dict[str, Any]:
    return {
        "rooms": sorted(
            ({"id": area.id, "name": area.name} for area in ar.async_get(hass).async_list_areas()),
            key=lambda room: room["name"].casefold(),
        ),
        "max_dashboards": MAX_DASHBOARDS,
        "nickname_max": NICKNAME_MAX,
        "colours": [
            {"name": name, "fill": f"#{fill:06x}", "text": f"#{text:06x}"} for name, fill, text in TILE_COLOURS
        ],
        "icons": [{"name": name, "icon": f"mdi:{name}"} for name in ICON_NAMES],
        "layouts": {name: len(rects) for name, rects in PRESETS.items()},
        "layout_shapes": {name: [list(rect) for rect in rects] for name, rects in PRESETS.items()},  # col, row, cols, rows
        "layout_labels": LAYOUT_LABELS,
        "tile_domains": list(TILE_DOMAINS),
        "settings_domains": SETTINGS,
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
            "settings": {key: entry.options.get(key) for key in SETTINGS},
            "choices": _choices(hass),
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


# --- Dashboards: add, rename, Room, Layout, reorder, remove ---------------------------------------------------------
# Each applies at once (the Dashboard list is not a draft) and answers {saved, errors} like save_dashboard. Home is
# always the first Dashboard: it cannot be removed or moved, nothing goes before it, and it has no Room.


def _store_dashboards(hass: HomeAssistant, entry: ConfigEntry, dashboards: list[dict[str, Any]]) -> None:
    # Answer once the options are stored, as save_dashboard does: the reload pushes to the Panel in the background.
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_DASHBOARDS: dashboards})


def _refused(connection: websocket_api.ActiveConnection, msg: dict[str, Any], **errors: str) -> None:
    connection.send_result(msg["id"], {"saved": False, "errors": errors})


def _dashboard_entry(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]):
    """The entry and its Dashboards, or None after answering that the Panel or the Dashboard is not there."""
    if (entry := _entry(hass, msg.get("entry_id"))) is None:
        connection.send_error(msg["id"], "not_found", "No Panel is set up")
        return None
    dashboards = dashboards_from_entry(entry.data, entry.options)
    if "index" in msg and not 0 <= msg["index"] < len(dashboards):
        _refused(connection, msg, base="unknown_dashboard")
        return None
    return entry, dashboards


def _fit_dashboard(dashboard: dict[str, Any], layout: str) -> dict[str, Any]:
    """The Dashboard in another Layout: Tiles that still exist keep their entity, Nickname, colour and icon."""
    count = len(PRESETS[layout])
    fitted = {**dashboard, CONF_LAYOUT: layout}
    fitted[CONF_TILES] = (list(dashboard[CONF_TILES]) + [None] * count)[:count]
    fitted.pop(CONF_TILE_OPTIONS, None)
    if options := dashboard.get(CONF_TILE_OPTIONS):
        options = (list(options) + [None] * count)[:count]
        options = [o if tile else None for o, tile in zip(options, fitted[CONF_TILES])]
        if any(options):
            fitted[CONF_TILE_OPTIONS] = options
    return fitted


def _check_details(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, str]:
    errors: dict[str, str] = {}
    if "name" in msg and not (msg["name"] or "").strip():
        errors["name"] = "name_required"
    if "layout" in msg and msg["layout"] not in PRESETS:
        errors["layout"] = "unknown_layout"
    if msg.get("room") and ar.async_get(hass).async_get_area(msg["room"]) is None:
        errors["room"] = "unknown_room"
    return errors


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/editor/add_dashboard",
        vol.Optional("entry_id"): str,
        vol.Required("name"): str,
        vol.Optional("layout", default=DEFAULT_LAYOUT): str,
        vol.Optional("room"): vol.Any(str, None),
    }
)
@websocket_api.require_admin
@callback
def ws_add_dashboard(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Add a Dashboard with no Tile set (its Tiles are set with save_dashboard)."""
    if (found := _dashboard_entry(hass, connection, msg)) is None:
        return
    entry, dashboards = found
    if errors := _check_details(hass, msg):
        _refused(connection, msg, **errors)
        return
    if len(dashboards) >= MAX_DASHBOARDS:
        _refused(connection, msg, base="too_many_dashboards")
        return
    layout = msg["layout"]
    dashboard: dict[str, Any] = {CONF_NAME: msg["name"].strip(), CONF_LAYOUT: layout, CONF_TILES: [None] * len(PRESETS[layout])}
    if msg.get("room"):
        dashboard[CONF_ROOM] = msg["room"]
    _store_dashboards(hass, entry, [*dashboards, dashboard])
    connection.send_result(msg["id"], {"saved": True, "errors": {}, "index": len(dashboards)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/editor/update_dashboard",
        vol.Optional("entry_id"): str,
        vol.Required("index"): int,
        vol.Optional("name"): str,
        vol.Optional("layout"): str,
        vol.Optional("room"): vol.Any(str, None),
    }
)
@websocket_api.require_admin
@callback
def ws_update_dashboard(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Rename a Dashboard, set or clear its Room, or change its Layout; what is not sent is kept."""
    if (found := _dashboard_entry(hass, connection, msg)) is None:
        return
    entry, dashboards = found
    if errors := _check_details(hass, msg):
        _refused(connection, msg, **errors)
        return
    index = msg["index"]
    dashboard = {**dashboards[index]}
    if "layout" in msg:
        dashboard = _fit_dashboard(dashboard, msg["layout"])
    if "name" in msg:
        dashboard[CONF_NAME] = msg["name"].strip()
    if "room" in msg:
        dashboard.pop(CONF_ROOM, None)
        if msg["room"] and index != 0:  # Home is where the Panel falls back to: it has no Room
            dashboard[CONF_ROOM] = msg["room"]
    updated = list(dashboards)
    updated[index] = dashboard
    _store_dashboards(hass, entry, updated)
    connection.send_result(msg["id"], {"saved": True, "errors": {}})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/editor/move_dashboard",
        vol.Optional("entry_id"): str,
        vol.Required("index"): int,
        vol.Required("direction"): vol.In(["up", "down"]),
    }
)
@websocket_api.require_admin
@callback
def ws_move_dashboard(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Move a Dashboard one place up or down. Home stays first and nothing goes before it."""
    if (found := _dashboard_entry(hass, connection, msg)) is None:
        return
    entry, dashboards = found
    index = msg["index"]
    target = index - 1 if msg["direction"] == "up" else index + 1
    if index == 0 or target < 1:
        _refused(connection, msg, base="home_stays_first")
        return
    if target >= len(dashboards):
        _refused(connection, msg, base="already_last")
        return
    updated = list(dashboards)
    updated[index], updated[target] = updated[target], updated[index]
    _store_dashboards(hass, entry, updated)
    connection.send_result(msg["id"], {"saved": True, "errors": {}})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/editor/remove_dashboard", vol.Optional("entry_id"): str, vol.Required("index"): int}
)
@websocket_api.require_admin
@callback
def ws_remove_dashboard(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Remove a Dashboard. Home cannot be removed. (Asking the owner to confirm is the page's step.)"""
    if (found := _dashboard_entry(hass, connection, msg)) is None:
        return
    entry, dashboards = found
    if msg["index"] == 0:
        _refused(connection, msg, base="home_cannot_be_removed")
        return
    _store_dashboards(hass, entry, [d for i, d in enumerate(dashboards) if i != msg["index"]])
    connection.send_result(msg["id"], {"saved": True, "errors": {}})


# --- Settings for the whole home: Weather, Room source, Voice list ------------------------------------------------------


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/editor/save_settings",
        vol.Optional("entry_id"): str,
        **{vol.Optional(key): vol.Any(str, None) for key in SETTINGS},
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save_settings(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Save the Weather entity, Room source and Voice list (what is not sent is kept; empty clears).

    The Voice list keeps its refusals (ADR 0007): a clash answers with the error and the entity in the way, and
    nothing is changed. The integration applies the alias and exposure when the saved options reload the entry.
    """
    if (entry := _entry(hass, msg.get("entry_id"))) is None:
        connection.send_error(msg["id"], "not_found", "No Panel is set up")
        return
    chosen = {key: (msg[key] or "").strip() or None for key in SETTINGS if key in msg}
    errors = {
        key: "wrong_domain" for key, value in chosen.items() if value and value.split(".", 1)[0] != SETTINGS[key]
    }
    details: dict[str, str] = {}
    if not errors and (voice_list := chosen.get(CONF_VOICE_LIST)):
        if clash := await async_find_voice_list_clash(hass, entry, voice_list):
            errors[CONF_VOICE_LIST], details["entity"] = clash
    if errors:
        connection.send_result(msg["id"], {"saved": False, "errors": errors, "details": details})
        return
    options = {**entry.options}
    for key, value in chosen.items():
        if value:
            options[key] = value
        else:
            options.pop(key, None)
    hass.config_entries.async_update_entry(entry, options=options)
    connection.send_result(msg["id"], {"saved": True, "errors": {}, "details": {}})
