"""Ticket 33: the Touch Panel Editor's websocket commands, for Tiles (ADR 0008).

The seam is the websocket API the Editor uses, observed through the stored options and what the fake Panel is (or is
not) pushed. The JavaScript is not tested here; docs/testing.md has its browser checklist.
"""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.colours import COLOUR_NAMES, TILE_COLOURS
from custom_components.esp_touch_panel.const import DOMAIN, TIMER_TILE
from custom_components.esp_touch_panel.icons import ICON_NAMES
from custom_components.esp_touch_panel.layout import NICKNAME_MAX, PRESETS

LAMP = "light.lamp"
BULB = "light.bulb"
GET = f"{DOMAIN}/editor/get"
SAVE = f"{DOMAIN}/editor/save_dashboard"


def dash(layout="four", tiles=None, tile_options=None, name="Home"):
    dashboard = {"name": name, "layout": layout, "tiles": tiles or [None] * len(PRESETS[layout])}
    if tile_options is not None:
        dashboard["tile_options"] = tile_options
    return dashboard


def tile(entity=None, nickname=None, colour=None, icon=None):
    return {"entity": entity, "nickname": nickname, "colour": colour, "icon": icon}


async def setup_panel(hass, dashboards=None, options=None):
    hass.states.async_set(LAMP, "off", {"friendly_name": "Lamp"})
    hass.states.async_set(BULB, "off", {"friendly_name": "Bulb"})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options=options if options is not None else {"dashboards": dashboards},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def call(client, command, **fields):
    await client.send_json_auto_id({"type": command, **fields})
    return await client.receive_json()


async def save(hass, client, entry, tiles, index=0, **fields):
    reply = await call(client, SAVE, index=index, tiles=tiles, **fields)
    await hass.async_block_till_done(wait_background_tasks=True)
    return reply["result"]


def stored_tiles(entry, index=0):
    return entry.options["dashboards"][index]["tiles"]


def stored_options(entry, index=0):
    return entry.options["dashboards"][index].get("tile_options")


# --- Who may use it -----------------------------------------------------------------------------------------------


async def test_a_user_who_is_not_an_admin_cannot_read_the_dashboards(hass, hass_ws_client, hass_read_only_access_token):
    await setup_panel(hass, [dash()])
    client = await hass_ws_client(hass, hass_read_only_access_token)

    reply = await call(client, GET)

    assert reply["success"] is False
    assert reply["error"]["code"] == "unauthorized"


async def test_a_user_who_is_not_an_admin_cannot_save(hass, hass_ws_client, hass_read_only_access_token):
    entry = await setup_panel(hass, [dash()])
    client = await hass_ws_client(hass, hass_read_only_access_token)

    reply = await call(client, SAVE, index=0, tiles=[tile(LAMP)] + [tile()] * 3)

    assert reply["success"] is False
    assert stored_tiles(entry) == [None] * 4


async def test_the_sidebar_entry_is_titled_touch_panel_editor_and_admin_only(hass):
    register = AsyncMock()
    hass.config.components.add("frontend")
    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    with patch("custom_components.esp_touch_panel.editor.panel_custom.async_register_panel", register):
        await setup_panel(hass, [dash()])

    register.assert_awaited_once()
    kwargs = register.await_args.kwargs
    assert kwargs["sidebar_title"] == "Touch Panel Editor"
    assert kwargs["require_admin"] is True


# --- Reading ------------------------------------------------------------------------------------------------------


async def test_the_editor_reads_each_dashboard_with_its_tiles(hass, hass_ws_client):
    await setup_panel(
        hass,
        [
            dash(
                "four",
                [LAMP, None, BULB, None],
                [{"nickname": "Ceiling", "colour": "teal", "icon": "lamp"}, None, None, None],
            ),
            dash("stacked", [BULB, TIMER_TILE], name="Kitchen"),
        ],
    )
    client = await hass_ws_client(hass)

    result = (await call(client, GET))["result"]

    home, kitchen = result["dashboards"]
    assert (home["name"], home["layout"], home["timer_tile"]) == ("Home", "four", 0)
    assert home["tiles"] == [
        tile(LAMP, "Ceiling", "teal", "lamp"), tile(), tile(BULB), tile(),
    ]
    assert (kitchen["name"], kitchen["layout"], kitchen["timer_tile"]) == ("Kitchen", "stacked", 2)
    assert kitchen["tiles"] == [tile(BULB), tile()]


async def test_the_editor_sends_the_choices_it_needs_from_python(hass, hass_ws_client):
    await setup_panel(hass, [dash()])
    client = await hass_ws_client(hass)

    choices = (await call(client, GET))["result"]["choices"]

    assert choices["nickname_max"] == NICKNAME_MAX
    assert [(c["name"], c["fill"], c["text"]) for c in choices["colours"]] == [
        (name, f"#{fill:06x}", f"#{text:06x}") for name, fill, text in TILE_COLOURS
    ]
    assert choices["icons"] == [{"name": name, "icon": f"mdi:{name}"} for name in ICON_NAMES]
    assert choices["layouts"] == {name: len(rects) for name, rects in PRESETS.items()}


async def test_a_dashboard_saved_before_tile_customisation_loads_as_it_was(hass, hass_ws_client):
    await setup_panel(hass, options={"layout": "stacked", "tiles": [LAMP, None]})
    client = await hass_ws_client(hass)

    (home,) = (await call(client, GET))["result"]["dashboards"]

    assert (home["name"], home["layout"]) == ("Home", "stacked")
    assert home["tiles"] == [tile(LAMP), tile()]


# --- Saving a Dashboard's Tiles -------------------------------------------------------------------------------------


async def test_saving_an_entity_stores_it_and_the_panel_receives_it(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    await fake_panel.connect()
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP), tile(BULB), tile(), tile()])

    assert result == {"saved": True, "errors": {}}
    assert stored_tiles(entry) == [LAMP, BULB, None, None]
    assert fake_panel.tiles[2]["label"] == "Bulb"


async def test_a_nickname_is_trimmed_and_stored(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash()])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, nickname="  Ceiling  "), tile(), tile(), tile()])

    assert stored_options(entry)[0] == {"nickname": "Ceiling"}


async def test_a_blank_nickname_is_not_stored(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[{"nickname": "Old"}, None, None, None])])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, nickname="   "), tile(), tile(), tile()])

    assert stored_options(entry) is None


async def test_a_nickname_over_the_limit_is_refused_against_its_field(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    await fake_panel.connect()
    pushes = len(fake_panel.tile_pushes)
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP, nickname="x" * (NICKNAME_MAX + 1)), tile(), tile(), tile()])

    assert result["saved"] is False
    assert result["errors"] == {"tiles.0.nickname": "nickname_too_long"}
    assert stored_options(entry) is None
    assert len(fake_panel.tile_pushes) == pushes


async def test_a_nickname_of_exactly_the_limit_is_saved(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash()])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP, nickname="x" * NICKNAME_MAX), tile(), tile(), tile()])

    assert result["saved"] is True


async def test_an_unknown_colour_is_refused_against_its_field(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP), tile(BULB, colour="chartreuse"), tile(), tile()])

    assert result == {"saved": False, "errors": {"tiles.1.colour": "unknown_colour"}}
    assert stored_tiles(entry) == [LAMP, None, None, None]


async def test_an_icon_outside_the_set_is_refused_against_its_field(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP, icon="rocket-launch"), tile(), tile(), tile()])

    assert result == {"saved": False, "errors": {"tiles.0.icon": "unknown_icon"}}


async def test_a_colour_and_an_icon_are_stored_by_name(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash()])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, colour=COLOUR_NAMES[0], icon=ICON_NAMES[0]), tile(), tile(), tile()])

    assert stored_options(entry)[0] == {"colour": COLOUR_NAMES[0], "icon": ICON_NAMES[0]}


async def test_changing_a_colour_keeps_the_rest_of_the_tile(hass, hass_ws_client):
    options = [{"nickname": "Ceiling", "colour": "teal", "icon": "lamp"}, None, None, None]
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=options)])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, nickname="Ceiling", colour="blue", icon="lamp"), tile(), tile(), tile()])

    assert stored_options(entry)[0] == {"nickname": "Ceiling", "colour": "blue", "icon": "lamp"}


async def test_changing_an_icon_keeps_the_rest_of_the_tile(hass, hass_ws_client):
    options = [{"nickname": "Ceiling", "colour": "teal", "icon": "lamp"}, None, None, None]
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=options)])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, nickname="Ceiling", colour="teal", icon="fan"), tile(), tile(), tile()])

    assert stored_options(entry)[0] == {"nickname": "Ceiling", "colour": "teal", "icon": "fan"}


async def test_clearing_a_colour_and_icon_removes_the_keys(hass, hass_ws_client):
    options = [{"nickname": "Ceiling", "colour": "teal", "icon": "lamp"}, None, None, None]
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=options)])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, nickname="Ceiling"), tile(), tile(), tile()])

    assert stored_options(entry)[0] == {"nickname": "Ceiling"}


async def test_a_tile_that_is_not_set_keeps_no_customisation(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP), tile(None, nickname="Ghost", colour="red", icon="lamp"), tile(), tile()])

    assert stored_options(entry) is None


async def test_the_timer_tile_replaces_the_entity_of_its_tile(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    await fake_panel.connect()
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP), tile(), tile(BULB, nickname="Timers"), tile()], timer_tile=3)

    assert stored_tiles(entry) == [LAMP, None, TIMER_TILE, None]
    assert stored_options(entry)[2] == {"nickname": "Timers"}
    assert fake_panel.timer_tile == 3


async def test_an_entity_a_tile_cannot_show_is_refused_against_its_field(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP), tile("lock.door"), tile(), tile()])

    assert result == {"saved": False, "errors": {"tiles.1.entity": "unsupported_entity"}}


async def test_a_dashboard_with_no_tiles_set_is_refused(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile()] * 4)

    assert result == {"saved": False, "errors": {"base": "no_tiles"}}
    assert stored_tiles(entry) == [LAMP, None, None, None]


async def test_the_wrong_number_of_tiles_for_the_layout_is_refused(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP)])

    assert result == {"saved": False, "errors": {"base": "wrong_tile_count"}}


async def test_saving_one_dashboard_leaves_the_others_alone(hass, hass_ws_client):
    other = dash("stacked", [BULB, None], [{"colour": "red"}, None], name="Kitchen")
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None]), other])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, nickname="A"), tile(), tile(), tile()])

    assert entry.options["dashboards"][1] == other
    assert entry.options["dashboards"][0]["name"] == "Home"


async def test_saving_keeps_the_dashboards_room(hass, hass_ws_client):
    room = {**dash("stacked", [BULB, None], name="Kitchen"), "room": "kitchen"}
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None]), room])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP), tile(LAMP)], index=1)

    assert entry.options["dashboards"][1]["room"] == "kitchen"


async def test_a_dashboard_that_does_not_exist_is_refused(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP)] * 4, index=5)

    assert result == {"saved": False, "errors": {"base": "unknown_dashboard"}}


async def test_a_refused_save_pushes_nothing_to_the_panel(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    await fake_panel.connect()
    before = (len(fake_panel.tile_pushes), len(fake_panel.layout_pushes), len(fake_panel.dashboard_pushes))
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, colour="nope"), tile(BULB), tile(), tile()])

    assert (len(fake_panel.tile_pushes), len(fake_panel.layout_pushes), len(fake_panel.dashboard_pushes)) == before


async def test_the_other_settings_survive_a_save(hass, hass_ws_client):
    entry = await setup_panel(
        hass, options={"dashboards": [dash(tiles=[LAMP, None, None, None])], "weather": "weather.home", "room_entity": "sensor.room"}
    )
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP, nickname="A"), tile(), tile(), tile()])

    assert (entry.options["weather"], entry.options["room_entity"]) == ("weather.home", "sensor.room")


# --- The options flow no longer edits Tiles ----------------------------------------------------------------------------


async def test_the_options_flow_has_no_tiles_step(hass):
    from custom_components.esp_touch_panel.config_flow import EspTouchPanelOptionsFlow

    assert not hasattr(EspTouchPanelOptionsFlow, "async_step_tiles")


async def test_renaming_a_dashboard_in_the_options_flow_keeps_its_tiles(hass):
    options = [{"nickname": "Ceiling", "colour": "teal"}, None, None, None]
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, BULB, None], tile_options=options)])
    flow = hass.config_entries.options

    result = await flow.async_init(entry.entry_id)
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "edit_dashboard"})
    result = await flow.async_configure(result["flow_id"], {"dashboard": "0"})
    result = await flow.async_configure(result["flow_id"], {"name": "Main", "layout": "four"})

    assert result["type"] == "create_entry"
    assert entry.options["dashboards"][0] == dash(tiles=[LAMP, None, BULB, None], tile_options=options, name="Main")


# --- What a save keeps ------------------------------------------------------------------------------------------------


async def test_the_limit_counts_the_trimmed_nickname(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash()])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP, nickname="  " + "x" * NICKNAME_MAX + "  "), tile(), tile(), tile()])

    assert result["saved"] is True


async def test_a_tiles_customisation_is_kept_when_its_entity_changes(hass, hass_ws_client):
    custom = {"nickname": "Ceiling", "colour": "teal", "icon": "lamp"}
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None], tile_options=[custom, None, None, None])])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(BULB, "Ceiling", "teal", "lamp"), tile(), tile(), tile()])

    assert stored_tiles(entry)[0] == BULB
    assert stored_options(entry)[0] == custom


async def test_choosing_no_timer_tile_removes_it(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, TIMER_TILE, None, None])])
    client = await hass_ws_client(hass)

    await save(hass, client, entry, [tile(LAMP), tile(), tile(), tile()], timer_tile=0)

    assert stored_tiles(entry) == [LAMP, None, None, None]


async def test_a_timer_tile_is_all_a_dashboard_needs(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile()] * 4, timer_tile=4)

    assert result["saved"] is True
    assert stored_tiles(entry) == [None, None, None, TIMER_TILE]


# --- The options flow's Dashboard step keeps Tiles ---------------------------------------------------------------------


async def test_changing_the_layout_in_the_options_flow_keeps_customisation_of_tiles_that_remain_and_drops_the_rest(hass):
    options = [{"nickname": "A", "colour": "red"}, {"icon": "lamp"}, {"nickname": "C"}, None]
    entry = await setup_panel(hass, [dash(tiles=[LAMP, BULB, LAMP, None], tile_options=options)])
    flow = hass.config_entries.options

    async def change_layout(layout):
        result = await flow.async_init(entry.entry_id)
        result = await flow.async_configure(result["flow_id"], {"next_step_id": "edit_dashboard"})
        result = await flow.async_configure(result["flow_id"], {"dashboard": "0"})
        await flow.async_configure(result["flow_id"], {"name": "Home", "layout": layout})

    await change_layout("stacked")
    assert stored_tiles(entry) == [LAMP, BULB]
    assert stored_options(entry) == options[:2]

    await change_layout("four")  # growing back does not bring Tile 3 back
    assert stored_tiles(entry) == [LAMP, BULB, None, None]
    assert stored_options(entry) == options[:2] + [None, None]


async def test_a_dashboard_added_in_the_options_flow_has_no_tile_set_until_the_editor_sets_one(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    flow = hass.config_entries.options
    result = await flow.async_init(entry.entry_id)
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "add_dashboard"})
    await flow.async_configure(result["flow_id"], {"name": "Kitchen", "layout": "stacked"})
    assert stored_tiles(entry, 1) == [None, None]
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(BULB, nickname="Bulb"), tile()], index=1)

    assert result["saved"] is True
    assert stored_options(entry, 1) == [{"nickname": "Bulb"}, None]


async def test_a_dashboard_with_no_tile_set_does_not_block_saving_another(hass, hass_ws_client):
    empty = dash("stacked", [None, None], name="Kitchen")
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None]), empty])
    client = await hass_ws_client(hass)

    result = await save(hass, client, entry, [tile(LAMP, nickname="A"), tile(), tile(), tile()])

    assert result["saved"] is True
    assert entry.options["dashboards"][1] == empty


async def test_a_save_is_answered_without_waiting_for_the_panel_to_ack(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, [dash(tiles=[LAMP, None, None, None])])
    await fake_panel.connect()
    fake_panel.ignore_next_pushes = 1000  # a Panel that never acks: the push keeps retrying in the background
    client = await hass_ws_client(hass)

    reply = await asyncio.wait_for(call(client, SAVE, index=0, tiles=[tile(LAMP, nickname="A")] + [tile()] * 3), 5)

    assert reply["result"] == {"saved": True, "errors": {}}
    assert stored_options(entry)[0] == {"nickname": "A"}
