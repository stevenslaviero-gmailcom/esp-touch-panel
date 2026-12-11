"""The 16 named Tile colours (ticket 31): the one definition the options form, the pushes and the firmware share.

Each colour is (name, fill, text): the Tile's background and the text colour readable on it (light text on dark
colours, dark text on light ones), as 0xRRGGBB. The firmware keeps the same table in
`firmware/components/panel_text/tile_colours.h`; `tests/test_tile_colour.py` checks the two agree.
"""

from __future__ import annotations

LIGHT_TEXT = 0xFFFFFF
DARK_TEXT = 0x15181C

TILE_COLOURS: tuple[tuple[str, int, int], ...] = (
    ("red", 0xC62828, LIGHT_TEXT),
    ("orange", 0xEF6C00, DARK_TEXT),
    ("yellow", 0xFDD835, DARK_TEXT),
    ("lime", 0xAFB42B, DARK_TEXT),
    ("green", 0x2E7D32, LIGHT_TEXT),
    ("mint", 0x80CBC4, DARK_TEXT),
    ("teal", 0x00796B, LIGHT_TEXT),
    ("cyan", 0x00ACC1, DARK_TEXT),
    ("sky", 0x4FC3F7, DARK_TEXT),
    ("blue", 0x1565C0, LIGHT_TEXT),
    ("indigo", 0x3949AB, LIGHT_TEXT),
    ("purple", 0x7B1FA2, LIGHT_TEXT),
    ("pink", 0xF48FB1, DARK_TEXT),
    ("magenta", 0xAD1457, LIGHT_TEXT),
    ("brown", 0x6D4C41, LIGHT_TEXT),
    ("white", 0xF5F5F5, DARK_TEXT),
)

COLOUR_NAMES: tuple[str, ...] = tuple(name for name, _, _ in TILE_COLOURS)


NO_COLOUR_RGB = [0, 0, 0]  # the picker cannot be emptied, so pure black means "no colour"


def rgb_of(name: str) -> list[int]:
    """The picker value (red, green, blue) of a named colour."""
    fill = next(fill for n, fill, _ in TILE_COLOURS if n == name)
    return [fill >> 16 & 255, fill >> 8 & 255, fill & 255]


def nearest_colour(rgb: list[int] | tuple[int, ...] | None) -> str | None:
    """The named colour closest to a picked (red, green, blue), or None for pure black or nothing picked."""
    if not rgb or len(rgb) != 3 or list(rgb) == NO_COLOUR_RGB:
        return None
    return min(COLOUR_NAMES, key=lambda name: sum((a - b) ** 2 for a, b in zip(rgb, rgb_of(name))))
