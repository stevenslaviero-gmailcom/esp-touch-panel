"""Seam (ticket 06): several Dashboards, the Dashboard bar and swiping, as seen by the Panel."""

import pytest
from homeassistant.data_entry_flow import InvalidData
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.esp_touch_panel.const import DOMAIN
from custom_components.esp_touch_panel.layout import MAX_DASHBOARDS, validate_dashboards

LAMPS = [f"light.lamp_{i}" for i in range(1, 9)]


def dash(name, layout="four", tiles=None):
    return {"name": name, "layout": layout, "tiles": tiles or [None] * 4}


async def setup_panel(hass, dashboards):
    for dashboard in dashboards:
        for entity in dashboard["tiles"]:
            if entity:
                hass.states.async_set(entity, "off", {"friendly_name": entity})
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


THREE = [
    dash("Home", "four", [LAMPS[0], None, None, None]),
    dash("Kitchen", "stacked", [LAMPS[1], LAMPS[2]]),
    dash("Bedroom", "single", [LAMPS[3]]),
]


async def test_panel_is_told_the_dashboard_list_and_shown_home_first(hass, fake_panel):
    await setup_panel(hass, THREE)
    await fake_panel.connect()

    assert fake_panel.dashboards == {"names": ["Home", "Kitchen", "Bedroom"], "current": 0}
    assert fake_panel.tiles[1]["label"] == LAMPS[0]


async def test_swipe_left_moves_to_the_next_dashboard_and_pushes_it(hass, fake_panel):
    await setup_panel(hass, THREE)
    await fake_panel.connect()

    await fake_panel.swipe("left")

    assert fake_panel.dashboards["current"] == 1
    assert fake_panel.layout == [(0, 0, 2, 1), (0, 1, 2, 1)]
    assert fake_panel.tiles[1]["label"] == LAMPS[1]
    assert fake_panel.tiles[2]["label"] == LAMPS[2]


async def test_swipe_right_goes_back(hass, fake_panel):
    await setup_panel(hass, THREE)
    await fake_panel.connect()

    await fake_panel.swipe("left")
    await fake_panel.swipe("left")
    assert fake_panel.dashboards["current"] == 2
    await fake_panel.swipe("right")

    assert fake_panel.dashboards["current"] == 1


async def test_swiping_past_either_end_stays_put(hass, fake_panel):
    await setup_panel(hass, THREE)
    await fake_panel.connect()

    await fake_panel.swipe("right")
    assert fake_panel.dashboards["current"] == 0
    await fake_panel.swipe("left")
    await fake_panel.swipe("left")
    await fake_panel.swipe("left")
    assert fake_panel.dashboards["current"] == 2


async def test_swiping_does_nothing_with_one_dashboard(hass, fake_panel):
    await setup_panel(hass, THREE[:1])
    await fake_panel.connect()
    pushes = len(fake_panel.layout_pushes)

    await fake_panel.swipe("left")

    assert fake_panel.dashboards == {"names": ["Home"], "current": 0}
    assert len(fake_panel.layout_pushes) == pushes


async def test_unknown_swipe_direction_is_ignored(hass, fake_panel):
    await setup_panel(hass, THREE)
    await fake_panel.connect()

    await fake_panel.swipe("up")

    assert fake_panel.dashboards["current"] == 0


async def test_tap_acts_on_the_dashboard_being_shown(hass, fake_panel):
    calls = async_mock_service(hass, "light", "toggle")
    await setup_panel(hass, THREE)
    await fake_panel.connect()

    await fake_panel.swipe("left")
    await fake_panel.tap(2)

    assert [c.data["entity_id"] for c in calls] == [LAMPS[2]]


async def test_tap_made_on_a_dashboard_no_longer_current_is_ignored(hass, fake_panel):
    calls = async_mock_service(hass, "light", "toggle")
    await setup_panel(hass, THREE)
    await fake_panel.connect()
    await fake_panel.swipe("left")

    await fake_panel.tap(1, dashboard=0)  # sent just before the swipe took effect

    assert calls == []


async def test_only_the_current_dashboards_entities_trigger_pushes(hass, fake_panel):
    await setup_panel(hass, THREE)
    await fake_panel.connect()
    pushes = len(fake_panel.tile_pushes)

    hass.states.async_set(LAMPS[3], "on", {"friendly_name": LAMPS[3]})  # on Bedroom
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(fake_panel.tile_pushes) == pushes

    await fake_panel.swipe("left")
    await fake_panel.swipe("left")
    assert fake_panel.tiles[1]["is_on"] is True  # shown fresh when Bedroom is reached


async def test_old_style_options_are_one_home_dashboard(hass, fake_panel):
    hass.states.async_set(LAMPS[0], "off")
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options={"layout": "stacked", "tiles": [LAMPS[0], None]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await fake_panel.connect()

    assert fake_panel.dashboards == {"names": ["Home"], "current": 0}
    assert fake_panel.layout == [(0, 0, 2, 1), (0, 1, 2, 1)]


# --- limits and validation -------------------------------------------------


def test_the_limit_is_eight_dashboards():
    assert MAX_DASHBOARDS == 8
    eight = [dash(f"D{i}", "single", [LAMPS[0]]) for i in range(8)]
    assert validate_dashboards(eight) is None
    assert validate_dashboards(eight + [dash("Nine", "single", [LAMPS[0]])]) == "too_many_dashboards"


def test_a_dashboard_needs_a_name_and_valid_tiles():
    assert validate_dashboards([]) == "no_dashboards"
    assert validate_dashboards([dash("  ", "single", [LAMPS[0]])]) == "name_required"
    assert validate_dashboards([dash("Home", "four", [None] * 4)]) == "no_tiles"


# --- options flow ------------------------------------------------------------


async def _menu(hass, entry):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "menu"
    return result


async def _step(hass, result, step):
    return await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": step}
    )


async def _submit(hass, result, data):
    return await hass.config_entries.options.async_configure(result["flow_id"], data)


async def test_owner_adds_a_dashboard(hass, fake_panel):
    entry = await setup_panel(hass, THREE[:1])
    await fake_panel.connect()

    result = await _step(hass, await _menu(hass, entry), "add_dashboard")
    result = await _submit(hass, result, {"name": "Garden", "layout": "stacked"})
    assert result["step_id"] == "tiles"
    hass.states.async_set(LAMPS[5], "off")
    result = await _submit(hass, result, {"tile_1": LAMPS[5]})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] == "create_entry"
    assert fake_panel.dashboards["names"] == ["Home", "Garden"]
    assert [d["name"] for d in entry.options["dashboards"]] == ["Home", "Garden"]


async def test_add_is_not_offered_once_there_are_eight(hass):
    eight = [dash(f"D{i}", "single", [LAMPS[i]]) for i in range(8)]
    entry = await setup_panel(hass, eight)

    result = await _menu(hass, entry)

    assert "add_dashboard" not in result["menu_options"]
    assert "edit_dashboard" in result["menu_options"]


async def test_owner_renames_and_edits_a_dashboard(hass, fake_panel):
    entry = await setup_panel(hass, THREE)
    await fake_panel.connect()

    result = await _step(hass, await _menu(hass, entry), "edit_dashboard")
    result = await _submit(hass, result, {"dashboard": "1"})
    result = await _submit(hass, result, {"name": "Cooking", "layout": "single"})
    result = await _submit(hass, result, {"tile_1": LAMPS[1]})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.dashboards["names"] == ["Home", "Cooking", "Bedroom"]
    assert entry.options["dashboards"][1]["layout"] == "single"


async def test_a_blank_name_is_rejected(hass):
    entry = await setup_panel(hass, THREE)

    result = await _step(hass, await _menu(hass, entry), "add_dashboard")
    result = await _submit(hass, result, {"name": "   ", "layout": "single"})

    assert result["type"] == "form"
    assert result["errors"] == {"base": "name_required"}


async def test_owner_removes_a_dashboard_but_never_home(hass, fake_panel):
    entry = await setup_panel(hass, THREE)
    await fake_panel.connect()

    result = await _step(hass, await _menu(hass, entry), "remove_dashboard")
    with pytest.raises(InvalidData):
        await _submit(hass, result, {"dashboard": "0"})  # Home is not a choice
    result = await _submit(hass, result, {"dashboard": "1"})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] == "create_entry"
    assert fake_panel.dashboards["names"] == ["Home", "Bedroom"]


async def test_remove_and_reorder_are_not_offered_with_only_home(hass):
    entry = await setup_panel(hass, THREE[:1])

    options = (await _menu(hass, entry))["menu_options"]

    assert "remove_dashboard" not in options
    assert "move_dashboard" not in options


async def test_owner_reorders_dashboards_and_home_stays_first(hass, fake_panel):
    entry = await setup_panel(hass, THREE)
    await fake_panel.connect()

    result = await _step(hass, await _menu(hass, entry), "move_dashboard")
    with pytest.raises(InvalidData):
        await _submit(hass, result, {"dashboard": "0", "position": "2"})  # Home cannot move
    with pytest.raises(InvalidData):
        await _submit(hass, result, {"dashboard": "2", "position": "1"})  # nothing goes before Home
    result = await _submit(hass, result, {"dashboard": "2", "position": "2"})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert result["type"] == "create_entry"
    assert fake_panel.dashboards["names"] == ["Home", "Bedroom", "Kitchen"]
    assert [d["name"] for d in entry.options["dashboards"]] == ["Home", "Bedroom", "Kitchen"]


async def test_dashboard_index_is_pushed_after_the_tiles_it_describes(hass, fake_panel):
    await setup_panel(hass, THREE)
    await fake_panel.connect()
    seqs = {
        "tile": max(p["seq"] for p in fake_panel.tile_pushes),
        "dashboards": fake_panel.dashboard_pushes[-1]["seq"],
    }
    assert seqs["dashboards"] > seqs["tile"]


async def test_panel_without_set_dashboards_still_gets_layout_and_tiles(hass, fake_panel):
    await setup_panel(hass, THREE)

    await fake_panel.connect_old_firmware()

    assert fake_panel.tiles[1]["label"] == LAMPS[0]
    assert fake_panel.dashboard_pushes == []


async def test_unknown_stored_layout_falls_back_instead_of_failing_setup(hass, fake_panel):
    await setup_panel(hass, [dash("Home", "four", [LAMPS[0]] + [None] * 3), dash("X", "gone", [None])])
    await fake_panel.connect()

    assert fake_panel.dashboards["names"] == ["Home", "X"]
