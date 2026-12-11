"""Ticket 30 (tile customisation): a Tile's Nickname replaces the entity's name on the Tile and its Detail view.

Seen only through the fake Panel (what is pushed) and the options flow (what is saved or refused).
"""

from homeassistant.data_entry_flow import InvalidData
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN, TIMER_TILE
from custom_components.esp_touch_panel.layout import NICKNAME_MAX

LAMP = "light.lamp"
BULB = "light.bulb"
CLIMATE = "climate.hall"
MISSING = "light.missing"  # not in Home Assistant (yet)


def nick(name):
    return {"nickname": name}


def dash(layout="four", tiles=None, tile_options=None, name="Home"):
    dashboard = {"name": name, "layout": layout, "tiles": tiles or [None] * 4}
    if tile_options is not None:
        dashboard["tile_options"] = tile_options
    return dashboard


def set_states(hass):
    hass.states.async_set(LAMP, "off", {"friendly_name": "Living room ceiling light group"})
    hass.states.async_set(BULB, "off", {"friendly_name": "Bulb"})
    hass.states.async_set(
        CLIMATE, "heat", {"friendly_name": "Hall heating", "hvac_modes": ["off", "heat"], "temperature": 20.0}
    )


async def setup_panel(hass, dashboards):
    set_states(hass)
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


# --- What the Panel is pushed -------------------------------------------------------------------------------------


async def test_a_tile_with_a_nickname_pushes_it_as_its_label(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["label"] == "Ceiling"


async def test_a_tile_without_a_nickname_pushes_the_entity_name(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, BULB, None, None], tile_options=[nick("Ceiling"), None, None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[2]["label"] == "Bulb"


async def test_an_entity_home_assistant_does_not_know_and_no_nickname_pushes_its_entity_id(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[MISSING, None, None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["label"] == MISSING


async def test_a_dashboard_saved_before_nicknames_pushes_the_same_tiles(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, BULB, None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[1] == {
        **fake_panel.tiles[1], "label": "Living room ceiling light group", "value": "Off", "is_on": False,
    }
    assert fake_panel.tiles[2]["label"] == "Bulb"
    assert fake_panel.tiles[3]["label"] == "Not set"


async def test_a_nickname_changes_only_the_label_not_the_value_or_state(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])])
    await fake_panel.connect()
    hass.states.async_set(LAMP, "on", {"friendly_name": "Living room ceiling light group"})
    await hass.async_block_till_done()

    assert (fake_panel.tiles[1]["value"], fake_panel.tiles[1]["is_on"]) == ("On", True)
    assert fake_panel.tiles[1]["label"] == "Ceiling"


async def test_a_not_set_tile_ignores_a_nickname(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[None, nick("Ghost"), None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[2]["label"] == "Not set"


async def test_the_timer_tile_pushes_its_nickname(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[TIMER_TILE, None, None, None], tile_options=[nick("Kitchen"), None, None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["label"] == "Kitchen"


async def test_the_detail_view_title_is_the_nickname(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[CLIMATE, None, None, None], tile_options=[nick("Hall"), None, None, None])])
    await fake_panel.connect()

    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.detail["title"] == "Hall"


async def test_the_detail_view_title_is_the_entity_name_without_a_nickname(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[CLIMATE, None, None, None])])
    await fake_panel.connect()

    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.detail["title"] == "Hall heating"


async def test_the_detail_view_keeps_the_nickname_while_the_entity_changes(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[CLIMATE, None, None, None], tile_options=[nick("Hall"), None, None, None])])
    await fake_panel.connect()
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)

    hass.states.async_set(CLIMATE, "off", {"friendly_name": "Hall heating", "hvac_modes": ["off", "heat"]})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.detail["title"] == "Hall"


async def test_a_nickname_shows_again_after_the_panel_reconnects(hass, fake_panel):
    await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])])
    await fake_panel.connect()
    fake_panel.disconnect()
    fake_panel.tile_pushes.clear()

    await fake_panel.connect()

    assert fake_panel.tiles[1]["label"] == "Ceiling"


async def test_a_nickname_saved_in_the_options_reaches_the_panel_without_a_reconnect(hass, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    await fake_panel.connect()

    hass.config_entries.async_update_entry(
        entry,
        options={"dashboards": [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])]},
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.tiles[1]["label"] == "Ceiling"


# --- The options flow ---------------------------------------------------------------------------------------------


async def _open_tiles_step(hass, entry, layout="four", name="Home", dashboard="0"):
    flow = hass.config_entries.options
    result = await flow.async_init(entry.entry_id)
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "edit_dashboard"})
    result = await flow.async_configure(result["flow_id"], {"dashboard": dashboard})
    return await flow.async_configure(result["flow_id"], {"name": name, "layout": layout})


async def _save_tiles(hass, flow_id, **fields):
    return await hass.config_entries.options.async_configure(flow_id, fields)


def saved_nicknames(entry):
    dashboard = entry.options["dashboards"][0]
    return [(o or {}).get("nickname") for o in dashboard.get("tile_options", [None] * len(dashboard["tiles"]))]


async def test_the_tiles_step_asks_for_a_nickname_per_tile(hass):
    entry = await setup_panel(hass, [dash("stacked", [LAMP, BULB])])

    result = await _open_tiles_step(hass, entry, "stacked")

    assert {"nickname_1", "nickname_2"} <= set(result["data_schema"].schema)
    assert "nickname_3" not in result["data_schema"].schema


async def test_a_nickname_typed_in_the_tiles_step_is_saved_trimmed(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    result = await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="  Ceiling  ")

    assert result["type"] == "create_entry"
    assert saved_nicknames(entry)[0] == "Ceiling"


async def test_a_blank_nickname_is_saved_as_none(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])])
    result = await _open_tiles_step(hass, entry)

    result = await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="   ")

    assert result["type"] == "create_entry"
    assert saved_nicknames(entry)[0] is None


async def test_the_form_shows_the_saved_nickname(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])])

    result = await _open_tiles_step(hass, entry)

    suggested = {k.schema: k.description["suggested_value"] for k in result["data_schema"].schema if k.description}
    assert suggested["nickname_1"] == "Ceiling"


async def test_a_nickname_at_the_limit_is_accepted(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    result = await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="x" * NICKNAME_MAX)

    assert result["type"] == "create_entry"


async def test_a_nickname_over_the_limit_is_refused_with_an_error_in_the_form(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    result = await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="x" * (NICKNAME_MAX + 1))

    assert result["type"] == "form"
    assert result["errors"] == {"nickname_1": "nickname_too_long"}
    assert "tile_options" not in entry.options["dashboards"][0]  # nothing saved


async def test_the_limit_counts_the_trimmed_nickname(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    result = await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="  " + "x" * NICKNAME_MAX + "  ")

    assert result["type"] == "create_entry"


async def test_a_nickname_set_in_the_options_flow_reaches_the_panel(hass, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    await fake_panel.connect()
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="Ceiling")
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.tiles[1]["label"] == "Ceiling"


async def test_a_nickname_is_kept_when_the_dashboard_is_renamed(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])])
    result = await _open_tiles_step(hass, entry, name="Downstairs")

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="Ceiling")

    assert entry.options["dashboards"][0]["name"] == "Downstairs"
    assert saved_nicknames(entry)[0] == "Ceiling"


async def test_a_nickname_is_kept_when_the_tiles_entity_changes(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=BULB, nickname_1="Ceiling")

    assert entry.options["dashboards"][0]["tiles"][0] == BULB
    assert saved_nicknames(entry)[0] == "Ceiling"


async def test_a_nickname_is_kept_when_the_tile_becomes_the_timer_tile(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[nick("Ceiling"), None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="Ceiling", timer_tile="1")

    assert entry.options["dashboards"][0]["tiles"][0] == TIMER_TILE
    assert saved_nicknames(entry)[0] == "Ceiling"


async def test_changing_the_layout_keeps_nicknames_of_tiles_that_remain_and_drops_the_rest(hass):
    entry = await setup_panel(
        hass,
        [dash(tiles=[LAMP, BULB, CLIMATE, None],
              tile_options=[nick("Ceiling"), nick("Bulb 2"), nick("Hall"), None])],
    )
    result = await _open_tiles_step(hass, entry, layout="stacked")  # two Tiles
    assert "nickname_3" not in result["data_schema"].schema

    # The form carries what it suggested: the first two nicknames only.
    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_1="Ceiling", tile_2=BULB, nickname_2="Bulb 2")
    saved = entry.options["dashboards"][0]

    assert saved["layout"] == "stacked"
    assert saved_nicknames(entry) == ["Ceiling", "Bulb 2"]

    # Growing back to four Tiles does not bring "Hall" back.
    result = await _open_tiles_step(hass, entry, layout="four")
    suggested = {k.schema: k.description["suggested_value"] for k in result["data_schema"].schema if k.description}
    assert "nickname_3" not in suggested


async def test_a_nickname_for_a_not_set_tile_is_not_saved(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP, nickname_2="Ghost")

    assert saved_nicknames(entry)[1] is None


async def test_saving_with_no_nicknames_stores_none_so_old_and_new_dashboards_match(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    await _save_tiles(hass, result["flow_id"], tile_1=LAMP)

    assert "tile_options" not in entry.options["dashboards"][0]


async def test_a_new_dashboard_can_be_given_nicknames(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    flow = hass.config_entries.options
    result = await flow.async_init(entry.entry_id)
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "add_dashboard"})
    result = await flow.async_configure(result["flow_id"], {"name": "Kitchen", "layout": "stacked"})

    await flow.async_configure(result["flow_id"], {"tile_1": BULB, "nickname_1": "Bulb"})

    assert entry.options["dashboards"][1]["tile_options"][0] == nick("Bulb")


async def test_the_tiles_step_still_refuses_an_unsupported_entity(hass):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    result = await _open_tiles_step(hass, entry)

    with pytest.raises(InvalidData):
        await _save_tiles(hass, result["flow_id"], tile_1="camera.front_door")
