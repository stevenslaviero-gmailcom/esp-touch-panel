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
