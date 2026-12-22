"""Layout presets: how Tiles occupy the 2x2 grid of Cells, and Dashboard config."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .colours import COLOUR_NAMES
from .icons import ICON_NAMES
from .const import CONF_COLOUR, CONF_ICON, CONF_DASHBOARDS, CONF_ENTITY_ID, CONF_LAYOUT, CONF_NAME, CONF_NICKNAME, CONF_ROOM, CONF_TILE_OPTIONS, CONF_TILES, HOME_NAME, TIMER_TILE

Rect = tuple[int, int, int, int]  # col, row, cols, rows, in Cells

# Tiles are numbered from 1 in reading order; each preset lists them in that order.
PRESETS: dict[str, tuple[Rect, ...]] = {
    "four": ((0, 0, 1, 1), (1, 0, 1, 1), (0, 1, 1, 1), (1, 1, 1, 1)),
    "side_by_side": ((0, 0, 1, 2), (1, 0, 1, 2)),
    "stacked": ((0, 0, 2, 1), (0, 1, 2, 1)),
    "big_left": ((0, 0, 1, 2), (1, 0, 1, 1), (1, 1, 1, 1)),
    "big_right": ((0, 0, 1, 1), (0, 1, 1, 1), (1, 0, 1, 2)),
    "big_top": ((0, 0, 2, 1), (0, 1, 1, 1), (1, 1, 1, 1)),
    "big_bottom": ((0, 0, 1, 1), (1, 0, 1, 1), (0, 1, 2, 1)),
    "single": ((0, 0, 2, 2),),
}
DEFAULT_LAYOUT = "four"
MAX_DASHBOARDS = 8
# Longest Nickname. A one-Cell Tile is 228 px wide and its label is drawn in the 14 px Montserrat (about 8 px a
# character on average, 14 px for the widest, "W"): 20 ordinary characters are about 160 px and fit, but 20 capital
# W's (280 px) would not. Owner's choice over the 12 that always fits.
NICKNAME_MAX = 20

# Entity domains each kind of Tile can show (more kinds may be added later).
TOGGLE_DOMAINS = ("light", "switch", "input_boolean", "fan")  # tap toggles
SENSOR_DOMAINS = ("sensor",)  # shows a value; tap does nothing
RUN_DOMAINS = ("scene", "script")  # tap runs it
LIST_DOMAINS = ("todo",)  # a List tile: shows the open items; tap opens the list to tick them off
DETAIL_DOMAINS = ("climate", "media_player", "weather", *LIST_DOMAINS)  # tap opens a Detail view
TILE_DOMAINS = (*TOGGLE_DOMAINS, *SENSOR_DOMAINS, *RUN_DOMAINS, *DETAIL_DOMAINS)


def entity_supported(entity: str) -> bool:
    """Whether a Tile can show this entity (the Timer tile's placeholder included)."""
    if entity == TIMER_TILE:
        return True
    domain, dot, object_id = entity.partition(".")
    return bool(dot and object_id) and domain in TILE_DOMAINS


def validate(layout: str, tiles: list[str | None]) -> str | None:
    """Return an error key if this Layout and entity choice is invalid, else None."""
    if layout not in PRESETS:
        return "unknown_layout"
    if len(tiles) != len(PRESETS[layout]):
        return "wrong_tile_count"
    if any(e and not entity_supported(e) for e in tiles):
        return "unsupported_entity"
    if not any(tiles):
        return "no_tiles"
    return None


def validate_dashboards(dashboards: list[dict[str, Any]]) -> str | None:
    """Return an error key if this Dashboard list is invalid, else None."""
    if not dashboards:
        return "no_dashboards"
    if len(dashboards) > MAX_DASHBOARDS:
        return "too_many_dashboards"
    for dashboard in dashboards:
        if not str(dashboard.get(CONF_NAME, "")).strip():
            return "name_required"
        if error := validate(dashboard.get(CONF_LAYOUT, ""), list(dashboard.get(CONF_TILES, []))):
            return error
    return None


def _fit(layout: str, tiles: list[Any]) -> list[Any]:
    tiles = list(tiles) + [None] * (len(PRESETS[layout]) - len(tiles))
    return tiles[: len(PRESETS[layout])]


def _tile_option(dashboard: Mapping[str, Any], position: int, key: str) -> Any:
    options = dashboard.get(CONF_TILE_OPTIONS) or []
    entry = options[position] if position < len(options) else None
    return (entry or {}).get(key) or None


def nickname_of(dashboard: Mapping[str, Any], position: int) -> str | None:
    """The Nickname of the Tile at `position` (0-based) of a Dashboard, or None."""
    return _tile_option(dashboard, position, CONF_NICKNAME)


def colour_of(dashboard: Mapping[str, Any], position: int) -> str | None:
    """The colour name of the Tile at `position` (0-based) of a Dashboard, or None (also for an unknown name)."""
    name = _tile_option(dashboard, position, CONF_COLOUR)
    return name if name in COLOUR_NAMES else None


def icon_of(dashboard: Mapping[str, Any], position: int) -> str | None:
    """The icon name chosen for the Tile at `position` (0-based) of a Dashboard, or None (also for an unknown name)."""
    name = _tile_option(dashboard, position, CONF_ICON)
    return name if name in ICON_NAMES else None


def dashboards_from_entry(
    data: Mapping[str, Any], options: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """The configured Dashboards, Home first: [{name, layout, tiles[, room]}, ...].

    Entries from before Dashboards held one Layout in the options (or, earlier still, one
    entity in the data); that is the Home dashboard.
    """
    if CONF_DASHBOARDS in options:
        raw = options[CONF_DASHBOARDS]
    elif CONF_LAYOUT in options:
        raw = [{CONF_NAME: HOME_NAME, CONF_LAYOUT: options[CONF_LAYOUT],
                CONF_TILES: options.get(CONF_TILES, [])}]
    else:
        raw = [{CONF_NAME: HOME_NAME, CONF_LAYOUT: DEFAULT_LAYOUT,
                CONF_TILES: [data.get(CONF_ENTITY_ID)]}]
    result = []
    for d in raw:
        layout = d[CONF_LAYOUT] if d[CONF_LAYOUT] in PRESETS else DEFAULT_LAYOUT
        dashboard = {CONF_NAME: d[CONF_NAME], CONF_LAYOUT: layout, CONF_TILES: _fit(layout, d[CONF_TILES])}
        if any(d.get(CONF_TILE_OPTIONS) or []):  # absent on Dashboards saved before Tile customisation
            dashboard[CONF_TILE_OPTIONS] = _fit(layout, d[CONF_TILE_OPTIONS])
        if d.get(CONF_ROOM) and result:  # Home (first) is where the Panel falls back to: it has no Room
            dashboard[CONF_ROOM] = d[CONF_ROOM]
        result.append(dashboard)
    return result
