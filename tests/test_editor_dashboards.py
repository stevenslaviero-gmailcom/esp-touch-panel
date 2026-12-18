"""Ticket 36: the Touch Panel Editor's websocket commands for Dashboards (ADR 0008).

Add, rename, Room, Layout, reorder and remove, observed through the stored options and what the fake Panel is (or is
not) pushed. The JavaScript is not tested here; docs/testing.md has its browser checklist.
"""

from homeassistant.helpers import area_registry as ar
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN, TIMER_TILE
from custom_components.esp_touch_panel.layout import MAX_DASHBOARDS

LAMP = "light.lamp"
BULB = "light.bulb"
ADD = f"{DOMAIN}/editor/add_dashboard"
UPDATE = f"{DOMAIN}/editor/update_dashboard"
MOVE = f"{DOMAIN}/editor/move_dashboard"
REMOVE = f"{DOMAIN}/editor/remove_dashboard"
GET = f"{DOMAIN}/editor/get"


def dash(name, layout="four", tiles=None, **extra):
    count = {"four": 4, "stacked": 2, "single": 1, "side_by_side": 2, "big_left": 3}[layout]
    return {"name": name, "layout": layout, "tiles": tiles or [None] * count, **extra}


async def setup_panel(hass, dashboards):
    hass.states.async_set(LAMP, "off", {"friendly_name": "Lamp"})
    hass.states.async_set(BULB, "off", {"friendly_name": "Bulb"})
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


async def call(hass, client, command, **fields):
    await client.send_json_auto_id({"type": command, **fields})
    reply = await client.receive_json()
    await hass.async_block_till_done(wait_background_tasks=True)
    return reply


async def result_of(hass, client, command, **fields):
    reply = await call(hass, client, command, **fields)
    assert reply["success"] is True, reply
    return reply["result"]


def names(entry):
    return [d["name"] for d in entry.options["dashboards"]]


THREE = [
    dash("Home", tiles=[LAMP, None, None, None]),
    dash("Kitchen", "stacked", [BULB, LAMP]),
    dash("Bedroom", "single", [LAMP]),
]


# --- Who may use it ---------------------------------------------------------------------------------------------


async def test_a_user_who_is_not_an_admin_cannot_change_dashboards(hass, hass_ws_client, hass_read_only_access_token):
    entry = await setup_panel(hass, THREE)
    client = await hass_ws_client(hass, hass_read_only_access_token)

    for command, fields in (
        (ADD, {"name": "X"}),
        (UPDATE, {"index": 1, "name": "X"}),
        (MOVE, {"index": 1, "direction": "down"}),
        (REMOVE, {"index": 1}),
    ):
        reply = await call(hass, client, command, **fields)
        assert reply["success"] is False
        assert reply["error"]["code"] == "unauthorized"

    assert names(entry) == ["Home", "Kitchen", "Bedroom"]


# --- Add ----------------------------------------------------------------------------------------------------------


async def test_adding_a_dashboard_stores_it_with_no_tile_set_and_the_panel_is_told(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, THREE[:1])
    await fake_panel.connect()
    client = await hass_ws_client(hass)

    result = await result_of(hass, client, ADD, name="  Garden ", layout="stacked")

    assert result == {"saved": True, "errors": {}, "index": 1}
    assert entry.options["dashboards"][1] == {"name": "Garden", "layout": "stacked", "tiles": [None, None]}
    assert fake_panel.dashboards["names"] == ["Home", "Garden"]


async def test_a_new_dashboard_without_a_layout_gets_the_default(hass, hass_ws_client):
    entry = await setup_panel(hass, THREE[:1])
    client = await hass_ws_client(hass)

    await result_of(hass, client, ADD, name="Garden")

    assert entry.options["dashboards"][1]["layout"] == "four"
    assert entry.options["dashboards"][1]["tiles"] == [None] * 4


async def test_a_dashboard_can_be_added_with_a_room(hass, hass_ws_client):
    entry = await setup_panel(hass, THREE[:1])
    garage = ar.async_get(hass).async_create("Garage")
    client = await hass_ws_client(hass)

    await result_of(hass, client, ADD, name="Garage", layout="single", room=garage.id)

    assert entry.options["dashboards"][1]["room"] == garage.id


async def test_adding_is_refused_for_a_blank_name_a_bad_layout_an_unknown_room_or_a_ninth_dashboard(hass, hass_ws_client):
    entry = await setup_panel(hass, THREE[:1])
    client = await hass_ws_client(hass)

    assert (await result_of(hass, client, ADD, name="   "))["errors"] == {"name": "name_required"}
    assert (await result_of(hass, client, ADD, name="X", layout="gone"))["errors"] == {"layout": "unknown_layout"}
    assert (await result_of(hass, client, ADD, name="X", room="nowhere"))["errors"] == {"room": "unknown_room"}
    assert names(entry) == ["Home"]

    full = await setup_panel_full(hass)
    reply = await result_of(hass, client, ADD, entry_id=full.entry_id, name="Ninth")
    assert reply["saved"] is False
    assert reply["errors"] == {"base": "too_many_dashboards"}
    assert len(full.options["dashboards"]) == MAX_DASHBOARDS


async def setup_panel_full(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Full",
        data={"panel_name": "full-panel"},
        options={"dashboards": [dash(f"D{i}", "single", [LAMP]) for i in range(MAX_DASHBOARDS)]},
        unique_id="full-panel",
    )
    entry.add_to_hass(hass)
    return entry


# --- Rename, Room -------------------------------------------------------------------------------------------------


async def test_renaming_a_dashboard_keeps_its_tiles_and_the_panel_is_told(hass, hass_ws_client, fake_panel):
    options = [{"nickname": "Ceiling", "colour": "teal"}, None, None, None]
    entry = await setup_panel(hass, [dash("Home", tiles=[LAMP, None, BULB, None], tile_options=options)])
    await fake_panel.connect()
    client = await hass_ws_client(hass)

    result = await result_of(hass, client, UPDATE, index=0, name="Main")

    assert result["saved"] is True
    assert entry.options["dashboards"][0] == dash("Main", tiles=[LAMP, None, BULB, None], tile_options=options)
    assert fake_panel.dashboards["names"] == ["Main"]


async def test_a_blank_name_is_refused_against_the_name_field_and_nothing_changes(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, THREE)
    await fake_panel.connect()
    pushes = len(fake_panel.dashboard_pushes)
    client = await hass_ws_client(hass)

    result = await result_of(hass, client, UPDATE, index=1, name="  ")

    assert result == {"saved": False, "errors": {"name": "name_required"}}
    assert names(entry) == ["Home", "Kitchen", "Bedroom"]
    assert len(fake_panel.dashboard_pushes) == pushes


async def test_setting_a_room_and_clearing_it(hass, hass_ws_client):
    entry = await setup_panel(hass, THREE)
    garage = ar.async_get(hass).async_create("Garage")
    client = await hass_ws_client(hass)

    await result_of(hass, client, UPDATE, index=1, room=garage.id)
    assert entry.options["dashboards"][1]["room"] == garage.id
    assert entry.options["dashboards"][1]["name"] == "Kitchen"  # what was not sent is kept

    await result_of(hass, client, UPDATE, index=1, room=None)
    assert "room" not in entry.options["dashboards"][1]


async def test_an_unknown_room_is_refused(hass, hass_ws_client):
    entry = await setup_panel(hass, THREE)
    client = await hass_ws_client(hass)

    result = await result_of(hass, client, UPDATE, index=1, room="nowhere")

    assert result == {"saved": False, "errors": {"room": "unknown_room"}}
    assert "room" not in entry.options["dashboards"][1]


async def test_home_cannot_be_linked_to_a_room(hass, hass_ws_client):
    entry = await setup_panel(hass, THREE)
    garage = ar.async_get(hass).async_create("Garage")
    client = await hass_ws_client(hass)

    await result_of(hass, client, UPDATE, index=0, room=garage.id)

    assert "room" not in entry.options["dashboards"][0]


async def test_an_unknown_dashboard_is_refused(hass, hass_ws_client):
    await setup_panel(hass, THREE)
    client = await hass_ws_client(hass)

    for command, fields in ((UPDATE, {"name": "X"}), (MOVE, {"direction": "up"}), (REMOVE, {})):
        result = await result_of(hass, client, command, index=7, **fields)
        assert result == {"saved": False, "errors": {"base": "unknown_dashboard"}}


# --- Layout -------------------------------------------------------------------------------------------------------


async def test_a_layout_change_keeps_tiles_that_remain_with_their_customisation_and_drops_the_rest(hass, hass_ws_client):
    options = [{"nickname": "A", "colour": "red"}, {"icon": "lamp"}, {"nickname": "C"}, None]
    entry = await setup_panel(hass, [dash("Home", tiles=[LAMP, BULB, LAMP, None], tile_options=options)])
    client = await hass_ws_client(hass)

    await result_of(hass, client, UPDATE, index=0, layout="stacked")
    assert entry.options["dashboards"][0]["tiles"] == [LAMP, BULB]
    assert entry.options["dashboards"][0]["tile_options"] == options[:2]

    await result_of(hass, client, UPDATE, index=0, layout="four")  # growing back does not bring Tile 3 back
    assert entry.options["dashboards"][0]["tiles"] == [LAMP, BULB, None, None]
    assert entry.options["dashboards"][0]["tile_options"] == options[:2] + [None, None]


async def test_a_layout_change_that_leaves_no_customisation_stores_none(hass, hass_ws_client):
    options = [None, None, {"nickname": "C"}, None]
    entry = await setup_panel(hass, [dash("Home", tiles=[LAMP, None, BULB, None], tile_options=options)])
    client = await hass_ws_client(hass)

    await result_of(hass, client, UPDATE, index=0, layout="stacked")

    assert "tile_options" not in entry.options["dashboards"][0]


async def test_the_timer_tile_stays_if_its_position_remains(hass, hass_ws_client):
    entry = await setup_panel(hass, [dash("Home", tiles=[LAMP, TIMER_TILE, None, None])])
    client = await hass_ws_client(hass)

    await result_of(hass, client, UPDATE, index=0, layout="stacked")

    assert entry.options["dashboards"][0]["tiles"] == [LAMP, TIMER_TILE]


async def test_the_panel_is_pushed_the_new_layout_and_the_tiles_that_remain(hass, hass_ws_client, fake_panel):
    await setup_panel(hass, [dash("Home", tiles=[LAMP, BULB, None, None])])
    await fake_panel.connect()
    client = await hass_ws_client(hass)

    await result_of(hass, client, UPDATE, index=0, layout="side_by_side")

    assert fake_panel.tiles[1]["label"] == "Lamp"
    assert fake_panel.tiles[2]["label"] == "Bulb"


async def test_an_unknown_layout_is_refused_and_nothing_changes(hass, hass_ws_client):
    entry = await setup_panel(hass, THREE)
    client = await hass_ws_client(hass)

    result = await result_of(hass, client, UPDATE, index=1, layout="gone")

    assert result == {"saved": False, "errors": {"layout": "unknown_layout"}}
    assert entry.options["dashboards"][1]["layout"] == "stacked"


# --- Reorder ------------------------------------------------------------------------------------------------------


async def test_moving_a_dashboard_up_and_down(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, THREE + [dash("Study", "single", [BULB])])
    await fake_panel.connect()
    client = await hass_ws_client(hass)

    await result_of(hass, client, MOVE, index=3, direction="up")
    assert names(entry) == ["Home", "Kitchen", "Study", "Bedroom"]
    assert fake_panel.dashboards["names"] == ["Home", "Kitchen", "Study", "Bedroom"]

    await result_of(hass, client, MOVE, index=1, direction="down")
    assert names(entry) == ["Home", "Study", "Kitchen", "Bedroom"]


async def test_home_stays_first_and_the_ends_do_not_move_further(hass, hass_ws_client):
    entry = await setup_panel(hass, THREE)
    client = await hass_ws_client(hass)

    assert (await result_of(hass, client, MOVE, index=0, direction="down"))["errors"] == {"base": "home_stays_first"}
    assert (await result_of(hass, client, MOVE, index=1, direction="up"))["errors"] == {"base": "home_stays_first"}
    assert (await result_of(hass, client, MOVE, index=2, direction="down"))["errors"] == {"base": "already_last"}

    assert names(entry) == ["Home", "Kitchen", "Bedroom"]


# --- Remove -------------------------------------------------------------------------------------------------------


async def test_removing_a_dashboard(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, THREE)
    await fake_panel.connect()
    client = await hass_ws_client(hass)

    result = await result_of(hass, client, REMOVE, index=1)

    assert result == {"saved": True, "errors": {}}
    assert names(entry) == ["Home", "Bedroom"]
    assert fake_panel.dashboards["names"] == ["Home", "Bedroom"]


async def test_home_cannot_be_removed(hass, hass_ws_client, fake_panel):
    entry = await setup_panel(hass, THREE)
    await fake_panel.connect()
    pushes = len(fake_panel.dashboard_pushes)
    client = await hass_ws_client(hass)

    result = await result_of(hass, client, REMOVE, index=0)

    assert result == {"saved": False, "errors": {"base": "home_cannot_be_removed"}}
    assert names(entry) == ["Home", "Kitchen", "Bedroom"]
    assert len(fake_panel.dashboard_pushes) == pushes


# --- Reading ------------------------------------------------------------------------------------------------------


async def test_the_editor_is_sent_the_rooms_and_the_limit_it_offers(hass, hass_ws_client):
    await setup_panel(hass, THREE)
    garage = ar.async_get(hass).async_create("Garage")
    client = await hass_ws_client(hass)

    choices = (await result_of(hass, client, GET))["choices"]

    assert {"id": garage.id, "name": "Garage"} in choices["rooms"]
    assert choices["max_dashboards"] == MAX_DASHBOARDS
    assert "four" in choices["layouts"]


# --- The options flow --------------------------------------------------------------------------------------------


async def test_configure_no_longer_offers_dashboard_steps_and_keeps_the_stored_dashboards(hass):
    entry = await setup_panel(hass, THREE)

    result = await hass.config_entries.options.async_init(entry.entry_id)

    assert result["type"] == "menu"
    assert result["menu_options"] == ["weather", "room_source", "voice_list"]
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "weather"})
    await hass.config_entries.options.async_configure(result["flow_id"], {})
    assert names(entry) == ["Home", "Kitchen", "Bedroom"]
