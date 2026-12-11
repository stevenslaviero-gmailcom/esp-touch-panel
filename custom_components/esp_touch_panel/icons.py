"""The curated Tile icons (ticket 32): the one definition the options form, the pushes and the firmware share.

Each icon is (name, codepoint): the Home Assistant `mdi:` name without its prefix and the Material Design Icons
(webfont v7.4.47) codepoint. The firmware keeps the same table in `firmware/components/panel_text/tile_icons.h`
and the same glyphs in the `mdi_tile` font of `firmware/esp_touch_panel.yaml`; `tests/test_tile_icon.py` checks
all three agree. The Panel only draws what it is told, so the choice of icon is made here (`resolve_icon`).
"""

from __future__ import annotations

TILE_ICONS: tuple[tuple[str, int], ...] = (
    ("lightbulb", 0xF0335),
    ("lightbulb-outline", 0xF0336),
    ("ceiling-light", 0xF0769),
    ("lamp", 0xF06B5),
    ("floor-lamp", 0xF08DD),
    ("toggle-switch", 0xF0521),
    ("power-plug", 0xF06A5),
    ("flash", 0xF0241),
    ("fan", 0xF0210),
    ("thermostat", 0xF0393),
    ("thermometer", 0xF050F),
    ("radiator", 0xF0438),
    ("air-conditioner", 0xF001B),
    ("water-percent", 0xF058E),
    ("gauge", 0xF029A),
    ("speaker", 0xF04C3),
    ("music", 0xF075A),
    ("television", 0xF0502),
    ("laptop", 0xF0322),
    ("weather-partly-cloudy", 0xF0595),
    ("eye", 0xF0208),
    ("palette-outline", 0xF0E0C),
    ("script-text", 0xF0BC2),
    ("timer-outline", 0xF051B),
    ("format-list-checks", 0xF0756),
    ("home-outline", 0xF06A1),
    ("sofa-outline", 0xF156D),
    ("bed-outline", 0xF0099),
    ("silverware-fork-knife", 0xF0A70),
    ("shower", 0xF09A0),
    ("door-closed", 0xF081B),
    ("garage", 0xF06D9),
    ("lock", 0xF033E),
    ("window-closed-variant", 0xF11DB),
    ("blinds", 0xF00AC),
    ("flower-outline", 0xF09F0),
    ("washing-machine", 0xF072A),
    ("robot-vacuum", 0xF070D),
    ("coffee-maker", 0xF109F),
)

ICON_NAMES: tuple[str, ...] = tuple(name for name, _ in TILE_ICONS)

# The icon of a Tile with no chosen icon and no usable icon of its own, by the entity's domain.
KIND_ICONS: dict[str, str] = {
    "light": "lightbulb",
    "switch": "toggle-switch",
    "input_boolean": "toggle-switch",
    "fan": "fan",
    "climate": "thermostat",
    "media_player": "speaker",
    "weather": "weather-partly-cloudy",
    "sensor": "eye",
    "scene": "palette-outline",
    "script": "script-text",
    "todo": "format-list-checks",
}
TIMER_ICON = "timer-outline"


def resolve_icon(chosen: str | None, domain: str | None, own: object = None) -> str:
    """The icon a Tile shows: the one chosen, else the entity's own `icon` if in the set, else its kind's default.

    `domain` is None for a Tile with no entity ("Not set": no icon, "") and "timer" for the Timer tile.
    """
    if domain is None:
        return ""
    if chosen in ICON_NAMES:
        return chosen
    if domain == "timer":
        return TIMER_ICON
    if isinstance(own, str) and own.startswith("mdi:") and own[4:] in ICON_NAMES:
        return own[4:]
    return KIND_ICONS.get(domain, "")
