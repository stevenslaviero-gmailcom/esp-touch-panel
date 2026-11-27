"""Layout presets: how Tiles occupy the 2x2 grid of Cells, and Dashboard config."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .const import CONF_ENTITY_ID, CONF_LAYOUT, CONF_TILES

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

# Entity domains the toggle Tile can drive (other Tile types arrive in later tickets).
TOGGLE_DOMAINS = ("light", "switch", "input_boolean", "fan")


def validate(layout: str, tiles: list[str | None]) -> str | None:
    """Return an error key if this Layout and entity choice is invalid, else None."""
    if layout not in PRESETS:
        return "unknown_layout"
    if len(tiles) != len(PRESETS[layout]):
        return "wrong_tile_count"
    if any(e and e.split(".", 1)[0] not in TOGGLE_DOMAINS for e in tiles):
        return "unsupported_entity"
    if not any(tiles):
        return "no_tiles"
    return None


def dashboard_from_entry(
    data: Mapping[str, Any], options: Mapping[str, Any]
) -> tuple[str, list[str | None]]:
    """The configured (layout, entity per Tile). Ticket-01 entries had one entity in data."""
    if CONF_LAYOUT in options:
        layout = options[CONF_LAYOUT]
        tiles = list(options.get(CONF_TILES, []))
    else:
        layout = DEFAULT_LAYOUT
        tiles = [data.get(CONF_ENTITY_ID)]
    tiles += [None] * (len(PRESETS[layout]) - len(tiles))
    return layout, tiles[: len(PRESETS[layout])]
