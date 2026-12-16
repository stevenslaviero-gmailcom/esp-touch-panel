"""Ticket 30 (tile customisation): a Tile's Nickname replaces the entity's name on the Tile and its Detail view.

Seen only through the fake Panel (what is pushed) and the options flow (what is saved or refused).
"""

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN, TIMER_TILE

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


