"""Ticket 32 (tile customisation): every Tile shows an icon, chosen or resolved by the integration.

Seen only through the fake Panel (what is pushed) and the options flow (what is saved or refused); the icon table is
also checked against the firmware's copies (header and font subset), as the three must not drift.
"""

import re
from pathlib import Path

import pytest

from custom_components.esp_touch_panel.const import TIMER_TILE
from custom_components.esp_touch_panel.icons import ICON_NAMES, KIND_ICONS, TILE_ICONS, TIMER_ICON

from .test_tile_colour import (
    CLIMATE,
    LAMP,
    PLAYER,
    SCENE,
    SCRIPT,
    SENSOR,
    TODO,
    WEATHER,
    dash,
    setup_panel,
)

ROOT = Path(__file__).parent.parent


def icon(name, **more):
    return {"icon": name, **more}


async def pushed(hass, fake_panel, entity, options=None, attributes=None):
    """The Tile push for `entity` as Tile 1, with `options` (its tile_options entry) and extra state attributes."""
    await setup_panel(hass, [dash(tiles=[entity, None, None, None], tile_options=[options, None, None, None] if options else None)])
    if attributes is not None:
        hass.states.async_set(entity, hass.states.get(entity).state, {**hass.states.get(entity).attributes, **attributes})
        await hass.async_block_till_done()
    await fake_panel.connect()
    return fake_panel.tiles[1]


# --- What the Panel is pushed -------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "entity,expected",
    [
        (LAMP, "lightbulb"),
        ("switch.kettle", "toggle-switch"),
        ("input_boolean.guest", "toggle-switch"),
        ("fan.bedroom", "fan"),
        (CLIMATE, "thermostat"),
        (PLAYER, "speaker"),
        (WEATHER, "weather-partly-cloudy"),
        (SENSOR, "eye"),
        (SCENE, "palette-outline"),
        (SCRIPT, "script-text"),
        (TODO, "format-list-checks"),
    ],
)
async def test_a_tile_with_no_chosen_icon_gets_the_default_for_its_kind(hass, fake_panel, entity, expected):
    await setup_panel(hass, [dash(tiles=[entity, None, None, None])])
    hass.states.async_set(entity, "on", {"friendly_name": "X"})
    await fake_panel.connect()

    assert fake_panel.tiles[1]["icon"] == expected


async def test_every_kind_the_tiles_can_show_has_a_default_icon(hass):
    from custom_components.esp_touch_panel.layout import TILE_DOMAINS

    assert set(TILE_DOMAINS) <= set(KIND_ICONS)
    assert set(KIND_ICONS.values()) | {TIMER_ICON} <= set(ICON_NAMES)


async def test_the_timer_tile_has_a_default_icon(hass, fake_panel):
    tile = await pushed(hass, fake_panel, TIMER_TILE)

    assert tile["icon"] == TIMER_ICON


async def test_a_not_set_tile_has_no_icon(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[None, icon("lamp"), None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[2]["icon"] == ""


async def test_a_chosen_icon_is_pushed(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, icon("ceiling-light"))

    assert tile["icon"] == "ceiling-light"


async def test_a_chosen_icon_wins_over_the_entitys_own_icon(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, icon("lamp"), {"icon": "mdi:fan"})

    assert tile["icon"] == "lamp"


async def test_the_entitys_own_icon_is_used_when_the_panel_can_draw_it(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, None, {"icon": "mdi:floor-lamp"})

    assert tile["icon"] == "floor-lamp"


async def test_an_entity_icon_the_panel_cannot_draw_falls_back_to_the_kind_default(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, None, {"icon": "mdi:rocket-launch"})

    assert tile["icon"] == "lightbulb"


async def test_an_entity_icon_from_another_set_falls_back_to_the_kind_default(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, None, {"icon": "phu:lamp"})

    assert tile["icon"] == "lightbulb"


async def test_a_saved_icon_that_is_not_in_the_set_falls_back_like_none(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, icon("rocket-launch"))

    assert tile["icon"] == "lightbulb"


async def test_an_entity_home_assistant_does_not_know_still_gets_its_kind_icon(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=["light.missing", None, None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["icon"] == "lightbulb"


async def test_a_chosen_icon_for_the_timer_tile_is_pushed(hass, fake_panel):
    tile = await pushed(hass, fake_panel, TIMER_TILE, icon("music"))

    assert tile["icon"] == "music"


async def test_an_icon_does_not_change_the_label_or_colour(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, icon("lamp"))

    assert (tile["label"], tile["colour"], tile["fill"]) == ("Lamp", "", False)


async def test_an_icon_works_with_a_nickname_and_a_colour(hass, fake_panel):
    tile = await pushed(hass, fake_panel, SENSOR, icon("gauge", nickname="Hall", colour="teal"))

    assert (tile["icon"], tile["label"], tile["colour"]) == ("gauge", "Hall", "teal")


async def test_a_dashboard_saved_before_icons_pushes_default_icons_and_no_colour(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, SENSOR, None, None])])
    await fake_panel.connect()

    tiles = fake_panel.tiles
    assert [(tiles[i]["icon"], tiles[i]["colour"]) for i in (1, 2, 3)] == [("lightbulb", ""), ("eye", ""), ("", "")]


async def test_an_icon_shows_again_after_the_panel_reconnects(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[SENSOR, None, None, None], tile_options=[icon("gauge"), None, None, None])])
    await fake_panel.connect()
    fake_panel.disconnect()
    fake_panel.tile_pushes.clear()

    await fake_panel.connect()

    assert fake_panel.tiles[1]["icon"] == "gauge"


async def test_an_icon_saved_in_the_options_reaches_the_panel_without_a_reconnect(hass, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[SENSOR, None, None, None])])
    await fake_panel.connect()

    hass.config_entries.async_update_entry(
        entry, options={"dashboards": [dash(tiles=[SENSOR, None, None, None], tile_options=[icon("gauge"), None, None, None])]}
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.tiles[1]["icon"] == "gauge"


# --- The icon table -----------------------------------------------------------------------------------------------


def test_the_icon_names_are_distinct_and_the_codepoints_are_mdi_private_use():
    assert len(set(ICON_NAMES)) == len(ICON_NAMES)
    assert len({code for _, code in TILE_ICONS}) == len(TILE_ICONS)
    assert all(0xF0000 <= code <= 0xFFFFD for _, code in TILE_ICONS)


def test_the_firmware_icon_table_matches_the_integrations():
    header = (ROOT / "firmware/components/panel_text/tile_icons.h").read_text()
    firmware = [(m[0], int(m[1], 16)) for m in re.findall(r'\{"([\w-]+)",\s*"\\U([0-9A-Fa-f]{8})"\}', header)]
    assert firmware == list(TILE_ICONS)


@pytest.mark.parametrize("font", ["mdi_tile", "mdi_tile_big"])
def test_the_firmware_font_subsets_hold_exactly_the_curated_icons(font):
    yaml = (ROOT / "firmware/esp_touch_panel.yaml").read_text()
    block = re.search(rf"id: {font}\n(?:    \w+: .*\n)*?    glyphs: \[([^\]]*)\]", yaml)
    assert block, f"{font} font missing"
    glyphs = [int(g, 16) for g in re.findall(r"\\U([0-9A-Fa-f]{8})", block.group(1))]
    assert sorted(glyphs) == sorted(code for _, code in TILE_ICONS)
