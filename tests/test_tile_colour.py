"""Ticket 31 (tile customisation): a Tile's colour fills it while on (switchable) or always (never on).

Seen only through the fake Panel (what is pushed) and the options flow (what is saved or refused); the colour table
is also checked against the firmware's copy, as the two must not drift.
"""

import re
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.colours import COLOUR_NAMES, TILE_COLOURS, rgb_of
from custom_components.esp_touch_panel.const import DOMAIN, TIMER_TILE

ROOT = Path(__file__).parent.parent
LAMP = "light.lamp"
CLIMATE = "climate.hall"
PLAYER = "media_player.den"
SENSOR = "sensor.temp"
SCENE = "scene.movie"
SCRIPT = "script.bedtime"
WEATHER = "weather.home"
TODO = "todo.shopping"


def colour(name, **more):
    return {"colour": name, **more}


def dash(layout="four", tiles=None, tile_options=None, name="Home"):
    dashboard = {"name": name, "layout": layout, "tiles": tiles or [None] * 4}
    if tile_options is not None:
        dashboard["tile_options"] = tile_options
    return dashboard


def set_states(hass, lamp="off"):
    hass.states.async_set(LAMP, lamp, {"friendly_name": "Lamp"})
    hass.states.async_set(CLIMATE, "heat", {"friendly_name": "Hall", "hvac_modes": ["off", "heat"], "temperature": 20.0})
    hass.states.async_set(PLAYER, "playing", {"friendly_name": "Den"})
    hass.states.async_set(SENSOR, "21.5", {"friendly_name": "Temp", "unit_of_measurement": "°C"})
    hass.states.async_set(SCENE, "unknown", {"friendly_name": "Movie"})
    hass.states.async_set(SCRIPT, "off", {"friendly_name": "Bedtime"})
    hass.states.async_set(WEATHER, "sunny", {"friendly_name": "Home", "temperature": 18.0})
    hass.states.async_set(TODO, "2", {"friendly_name": "Shopping"})


async def setup_panel(hass, dashboards, lamp="off"):
    set_states(hass, lamp)
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options={"dashboards": dashboards},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def pushed(hass, fake_panel, entity, name, lamp="off"):
    """The Tile push for `entity` on a Dashboard where it is Tile 1 with the colour `name` (None: uncoloured)."""
    options = None if name is None else [colour(name), None, None, None]
    await setup_panel(hass, [dash(tiles=[entity, None, None, None], tile_options=options)], lamp)
    await fake_panel.connect()
    return fake_panel.tiles[1]


# --- What the Panel is pushed -------------------------------------------------------------------------------------


@pytest.mark.parametrize("entity", [LAMP, CLIMATE, PLAYER])
async def test_a_coloured_switchable_tile_is_pushed_with_its_colour_and_filled_while_on(hass, fake_panel, entity):
    tile = await pushed(hass, fake_panel, entity, "blue", lamp="on")

    assert (tile["colour"], tile["is_on"], tile["fill"]) == ("blue", True, True)


async def test_a_coloured_switchable_tile_is_not_filled_while_off(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, "blue", lamp="off")

    assert (tile["colour"], tile["is_on"], tile["fill"]) == ("blue", False, False)


async def test_a_coloured_tile_changes_fill_when_the_entity_turns_on(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[colour("pink"), None, None, None])])
    await fake_panel.connect()

    hass.states.async_set(LAMP, "on", {"friendly_name": "Lamp"})
    await hass.async_block_till_done()

    assert fake_panel.tiles[1]["fill"] is True


@pytest.mark.parametrize("entity", [SENSOR, SCENE, SCRIPT, WEATHER, TODO, TIMER_TILE])
async def test_a_coloured_never_on_tile_is_always_filled(hass, fake_panel, entity):
    tile = await pushed(hass, fake_panel, entity, "green")

    assert (tile["colour"], tile["is_on"], tile["fill"]) == ("green", False, True)


async def test_an_unavailable_coloured_switchable_tile_shows_as_off(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[colour("red"), None, None, None])], "on")
    await fake_panel.connect()

    hass.states.async_set(LAMP, "unavailable")
    await hass.async_block_till_done()

    assert (fake_panel.tiles[1]["colour"], fake_panel.tiles[1]["fill"]) == ("red", False)


async def test_an_unavailable_coloured_never_on_tile_is_not_filled(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[SENSOR, None, None, None], tile_options=[colour("red"), None, None, None])])
    await fake_panel.connect()

    hass.states.async_set(SENSOR, "unavailable")
    await hass.async_block_till_done()

    assert fake_panel.tiles[1]["fill"] is False


async def test_a_coloured_sensor_whose_state_is_unknown_is_not_filled(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[SENSOR, None, None, None], tile_options=[colour("red"), None, None, None])])
    await fake_panel.connect()

    hass.states.async_set(SENSOR, "unknown")
    await hass.async_block_till_done()

    assert fake_panel.tiles[1]["fill"] is False


async def test_an_entity_home_assistant_does_not_know_is_not_filled(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=["light.missing", None, None, None], tile_options=[colour("red"), None, None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["fill"] is False


@pytest.mark.parametrize("entity,on", [(LAMP, "on"), (SENSOR, "on")])
async def test_an_uncoloured_tile_is_pushed_with_no_colour_and_no_fill(hass, fake_panel, entity, on):
    tile = await pushed(hass, fake_panel, entity, None, lamp=on)

    assert (tile["colour"], tile["fill"]) == ("", False)


async def test_an_uncoloured_switchable_tile_still_says_on_so_the_panel_shows_amber(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, None, lamp="on")

    assert tile["is_on"] is True


async def test_a_not_set_tile_ignores_a_colour(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[None, colour("red"), None, None])])
    await fake_panel.connect()

    assert (fake_panel.tiles[2]["colour"], fake_panel.tiles[2]["fill"]) == ("", False)


async def test_a_colour_alone_leaves_the_label_as_the_entity_name(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, "blue")

    assert tile["label"] == "Lamp"


async def test_a_nickname_alone_pushes_no_colour(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[{"nickname": "Ceiling"}, None, None, None])])
    await fake_panel.connect()

    assert (fake_panel.tiles[1]["label"], fake_panel.tiles[1]["colour"]) == ("Ceiling", "")


async def test_a_dashboard_saved_before_colours_pushes_no_colour(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, SENSOR, None, None])])
    await fake_panel.connect()

    assert [(fake_panel.tiles[i]["colour"], fake_panel.tiles[i]["fill"]) for i in (1, 2, 3)] == [("", False)] * 3


async def test_an_unknown_saved_colour_pushes_no_colour(hass, fake_panel):
    tile = await pushed(hass, fake_panel, LAMP, "chartreuse")

    assert (tile["colour"], tile["fill"]) == ("", False)


async def test_a_colour_shows_again_after_the_panel_reconnects(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[SENSOR, None, None, None], tile_options=[colour("teal"), None, None, None])])
    await fake_panel.connect()
    fake_panel.disconnect()
    fake_panel.tile_pushes.clear()

    await fake_panel.connect()

    assert fake_panel.tiles[1]["colour"] == "teal"


async def test_a_colour_saved_in_the_options_reaches_the_panel_without_a_reconnect(hass, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[SENSOR, None, None, None])])
    await fake_panel.connect()

    hass.config_entries.async_update_entry(
        entry,
        options={"dashboards": [dash(tiles=[SENSOR, None, None, None], tile_options=[colour("teal"), None, None, None])]},
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert (fake_panel.tiles[1]["colour"], fake_panel.tiles[1]["fill"]) == ("teal", True)


# --- The options flow ---------------------------------------------------------------------------------------------


async def _open_tiles_step(hass, entry, layout="four", name="Home", dashboard="0"):
    flow = hass.config_entries.options
    result = await flow.async_init(entry.entry_id)
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "edit_dashboard"})
    result = await flow.async_configure(result["flow_id"], {"dashboard": dashboard})
    return await flow.async_configure(result["flow_id"], {"name": name, "layout": layout})


async def _save_tiles(hass, flow_id, **fields):
    return await hass.config_entries.options.async_configure(flow_id, fields)


def saved_colours(entry):
    dashboard = entry.options["dashboards"][0]
    return [(o or {}).get("colour") for o in dashboard.get("tile_options", [None] * len(dashboard["tiles"]))]


def saved_nicknames(entry):
    dashboard = entry.options["dashboards"][0]
    return [(o or {}).get("nickname") for o in dashboard.get("tile_options", [None] * len(dashboard["tiles"]))]


def suggested_values(result):
    return {k.schema: k.description["suggested_value"] for k in result["data_schema"].schema if k.description}


async def test_the_tiles_step_asks_for_a_colour_per_tile(hass):
    entry = await setup_panel(hass, [dash("stacked", [LAMP, SENSOR])])

    result = await _open_tiles_step(hass, entry, "stacked")

    assert {"colour_1", "colour_2"} <= set(result["data_schema"].schema)
    assert "colour_3" not in result["data_schema"].schema


async def test_the_colour_picker_is_a_colour_picker(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])

    result = await _open_tiles_step(hass, entry)

    picker = next(v for k, v in result["data_schema"].schema.items() if k.schema == "colour_1")
    assert type(picker).__name__ == "ColorRGBSelector"


async def test_a_picked_colour_is_saved_as_the_nearest_of_the_sixteen(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=[20, 110, 190])  # near Blue (21, 101, 192)

    assert saved_colours(entry)[0] == "blue"


async def test_picking_black_means_no_colour(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[colour("blue"), None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=[0, 0, 0])

    assert saved_colours(entry)[0] is None


async def test_a_colour_chosen_in_the_tiles_step_is_saved(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    result = await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=rgb_of("blue"))

    assert result["type"] == "create_entry"
    assert saved_colours(entry)[0] == "blue"


async def test_a_colour_alone_is_saved_with_no_nickname(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=rgb_of("blue"))

    assert (saved_colours(entry)[0], saved_nicknames(entry)[0]) == ("blue", None)


async def test_a_colour_and_a_nickname_are_saved_together(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=rgb_of("blue"), nickname_1="Ceiling")

    assert (saved_colours(entry)[0], saved_nicknames(entry)[0]) == ("blue", "Ceiling")


async def test_a_nickname_alone_is_still_saved_with_no_colour(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="Ceiling")

    assert (saved_colours(entry)[0], saved_nicknames(entry)[0]) == (None, "Ceiling")


async def test_a_colour_that_is_not_one_of_the_sixteen_is_refused(hass):
    from homeassistant.data_entry_flow import InvalidData

    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    with pytest.raises(InvalidData):
        await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1="chartreuse")


async def test_leaving_the_colour_empty_stores_none(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[colour("blue"), None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP)

    assert saved_colours(entry)[0] is None


async def test_the_form_shows_the_saved_colour(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[colour("blue"), None, None, None])])

    result = await _open_tiles_step(hass, entry)

    assert suggested_values(result)["colour_1"] == rgb_of("blue")


async def test_a_refused_form_comes_back_with_the_colour_as_chosen(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    result = await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=rgb_of("blue"), nickname_1="x" * 40)

    assert result["type"] == "form"
    assert suggested_values(result)["colour_1"] == rgb_of("blue")


async def test_a_colour_is_kept_when_the_dashboard_is_renamed(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[colour("blue"), None, None, None])])
    result = await _open_tiles_step(hass, entry, name="Downstairs")

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=rgb_of("blue"))

    assert entry.options["dashboards"][0]["name"] == "Downstairs"
    assert saved_colours(entry)[0] == "blue"


async def test_a_colour_is_kept_when_the_tiles_entity_changes(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[colour("blue"), None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=SENSOR, colour_1=rgb_of("blue"))

    assert saved_colours(entry)[0] == "blue"


async def test_a_colour_is_kept_when_the_tile_becomes_the_timer_tile(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[colour("blue"), None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=rgb_of("blue"), timer_tile="1")

    assert entry.options["dashboards"][0]["tiles"][0] == TIMER_TILE
    assert saved_colours(entry)[0] == "blue"


async def test_changing_the_layout_keeps_colours_of_tiles_that_remain_and_drops_the_rest(hass):
    entry = await setup_panel(
        hass,
        [dash(tiles=[LAMP, SENSOR, SCENE, None], tile_options=[colour("red"), colour("green"), colour("blue"), None])],
    )
    result = await _open_tiles_step(hass, entry, layout="stacked")
    assert "colour_3" not in result["data_schema"].schema

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_1=rgb_of("red"), tile_2=SENSOR, colour_2=rgb_of("green"))

    assert saved_colours(entry) == ["red", "green"]
    result = await _open_tiles_step(hass, entry, layout="four")
    assert "colour_3" not in suggested_values(result)


async def test_a_colour_for_a_not_set_tile_is_not_saved(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, colour_2=rgb_of("red"))

    assert saved_colours(entry)[1] is None


async def test_a_colour_set_in_the_options_flow_reaches_the_panel(hass, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[SENSOR, None, None, None])])
    await fake_panel.connect()
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=SENSOR, colour_1=rgb_of("orange"))
    await hass.async_block_till_done(wait_background_tasks=True)

    assert (fake_panel.tiles[1]["colour"], fake_panel.tiles[1]["fill"]) == ("orange", True)


# --- The colour table ---------------------------------------------------------------------------------------------


def _luminance(rgb):
    def channel(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    return 0.2126 * channel(rgb >> 16 & 255) + 0.7152 * channel(rgb >> 8 & 255) + 0.0722 * channel(rgb & 255)


def _contrast(a, b):
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_there_are_sixteen_distinct_colours():
    assert len(set(COLOUR_NAMES)) == 16
    assert len({fill for _, fill, _ in TILE_COLOURS}) == 16


@pytest.mark.parametrize("name,fill,text", TILE_COLOURS)
def test_the_text_colour_of_each_colour_is_readable_on_it(name, fill, text):
    assert _contrast(fill, text) >= 4.5


def test_the_firmware_colour_table_matches_the_integrations():
    header = (ROOT / "firmware/components/panel_text/tile_colours.h").read_text()
    firmware = [
        (m[0], int(m[1], 16), int(m[2], 16))
        for m in re.findall(r'\{"(\w+)",\s*0x([0-9A-Fa-f]{6}),\s*0x([0-9A-Fa-f]{6})\}', header)
    ]
    assert firmware == list(TILE_COLOURS)
