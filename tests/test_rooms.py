"""Seam (ticket 12): Room detection and Dashboard switching, as seen by the Panel.

A fake Room source (a sensor holding the Room's name, like Bermuda's Area sensor) stands in for
Bluetooth; the fake Panel reports touches. Each Dashboard can be linked to a Home Assistant area.
"""

from datetime import timedelta

import pytest
from homeassistant.helpers import area_registry as ar
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.esp_touch_panel.const import DOMAIN
from custom_components.esp_touch_panel.layout import dashboards_from_entry

ROOM_SENSOR = "sensor.panel_area"
LAMPS = [f"light.lamp_{i}" for i in range(1, 4)]


def dash(name, tile, room=None):
    d = {"name": name, "layout": "single", "tiles": [tile]}
    if room:
        d["room"] = room
    return d


async def setup_panel(hass, room_state=None, with_source=True, home_tile=LAMPS[0], **extra_options):
    areas = ar.async_get(hass)
    kitchen = areas.async_create("Kitchen")
    bedroom = areas.async_create("Bedroom")
    for lamp in LAMPS:
        hass.states.async_set(lamp, "off", {"friendly_name": lamp})
    if room_state is not None:
        hass.states.async_set(ROOM_SENSOR, room_state)
    options = {
        "dashboards": [
            dash("Home", home_tile),
            dash("Kitchen", LAMPS[1], kitchen.id),
            dash("Bedroom", LAMPS[2], bedroom.id),
        ],
        **({"room_entity": ROOM_SENSOR} if with_source else {}),
        **extra_options,
    }
    entry = MockConfigEntry(
        domain=DOMAIN, title="ESP Touch Panel", data={"panel_name": "esp-touch-panel"}, options=options
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


_clock = []


@pytest.fixture(autouse=True)
def _frozen_clock(freezer):
    _clock[:] = [freezer]


async def wait(hass, seconds):
    """Let `seconds` pass (relative to now)."""
    _clock[0].tick(timedelta(seconds=seconds))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


async def move_to(hass, room):
    hass.states.async_set(ROOM_SENSOR, room)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_changing_room_shows_the_name_now_and_switches_dashboard_after_five_seconds(hass, fake_panel):
    await setup_panel(hass, "Bedroom")
    await fake_panel.connect()
    await move_to(hass, "Kitchen")

    assert fake_panel.status_pushes[-1]["room"] == "Kitchen"
    assert fake_panel.dashboards["current"] != 1  # not yet
    await wait(hass, 4)
    assert fake_panel.dashboards["current"] != 1

    await wait(hass, 2)

    assert fake_panel.dashboards["current"] == 1
    assert fake_panel.tiles[1]["label"] == LAMPS[1]


async def test_walking_between_the_two_rooms_switches_each_time(hass, fake_panel):
    await setup_panel(hass, "Kitchen")
    await fake_panel.connect()
    await move_to(hass, "Bedroom")
    await wait(hass, 6)
    assert fake_panel.dashboards["current"] == 2

    await move_to(hass, "Kitchen")
    await wait(hass, 6)

    assert fake_panel.dashboards["current"] == 1


async def test_a_touch_during_the_wait_restarts_the_five_seconds(hass, fake_panel):
    await setup_panel(hass, "Bedroom")
    await fake_panel.connect()
    await move_to(hass, "Kitchen")
    await wait(hass, 3)

    await fake_panel.touch()
    await wait(hass, 3)  # 3 s after the touch (6 s after the move)
    assert fake_panel.dashboards["current"] != 1

    await wait(hass, 3)  # 6 s after the touch

    assert fake_panel.dashboards["current"] == 1


async def test_taps_and_swipes_count_as_touch(hass, fake_panel):
    await setup_panel(hass, "Bedroom")
    await fake_panel.connect()
    await move_to(hass, "Kitchen")
    await wait(hass, 3)

    await fake_panel.tap(1)
    await wait(hass, 3)

    assert fake_panel.dashboards["current"] != 1


async def test_pin_holds_the_dashboard_through_a_change_of_room(hass, fake_panel):
    await setup_panel(hass, "Bedroom")
    await fake_panel.connect()
    await fake_panel.pin()
    assert fake_panel.pinned is True

    await move_to(hass, "Kitchen")
    await wait(hass, 10)

    assert fake_panel.dashboards["current"] != 1
    assert fake_panel.status_pushes[-1]["room"] == "Kitchen"  # the Status bar still follows


async def test_unpinning_lets_the_next_change_of_room_switch(hass, fake_panel):
    await setup_panel(hass, "Bedroom")
    await fake_panel.connect()
    await fake_panel.pin()
    await fake_panel.pin()  # tap again to unpin
    assert fake_panel.pinned is False

    await move_to(hass, "Kitchen")
    await wait(hass, 6)

    assert fake_panel.dashboards["current"] == 1


async def test_pinning_during_the_wait_cancels_the_switch(hass, fake_panel):
    await setup_panel(hass, "Bedroom")
    await fake_panel.connect()
    await move_to(hass, "Kitchen")
    await wait(hass, 2)

    await fake_panel.pin()
    await wait(hass, 10)

    assert fake_panel.dashboards["current"] != 1


async def test_no_room_shows_the_home_dashboard_and_home_in_the_status_bar(hass, fake_panel):
    await setup_panel(hass, "Kitchen")
    await fake_panel.connect()
    assert fake_panel.dashboards["current"] == 1  # shown at once on start-up

    await move_to(hass, "not_home")
    assert fake_panel.status_pushes[-1]["room"] == "Home"
    await wait(hass, 6)

    assert fake_panel.dashboards["current"] == 0


async def test_unavailable_source_counts_as_no_room(hass, fake_panel):
    await setup_panel(hass, "Kitchen")
    await fake_panel.connect()

    await move_to(hass, "unavailable")
    await wait(hass, 6)

    assert fake_panel.dashboards["current"] == 0
    assert fake_panel.status_pushes[-1]["room"] == "Home"


async def test_a_room_with_no_linked_dashboard_shows_home_but_names_the_room(hass, fake_panel):
    await setup_panel(hass, "Kitchen")
    await fake_panel.connect()

    await move_to(hass, "Garage")
    await wait(hass, 6)

    assert fake_panel.dashboards["current"] == 0
    assert fake_panel.status_pushes[-1]["room"] == "Garage"


async def test_a_room_already_detected_at_start_is_shown_without_waiting(hass, fake_panel):
    await setup_panel(hass, "Bedroom")
    await fake_panel.connect()

    assert fake_panel.dashboards["current"] == 2
    assert fake_panel.status_pushes[-1]["room"] == "Bedroom"


async def test_room_names_match_ignoring_case(hass, fake_panel):
    await setup_panel(hass, "kitchen")
    await fake_panel.connect()

    assert fake_panel.dashboards["current"] == 1


async def test_the_sources_area_id_attribute_is_used_when_it_has_one(hass, fake_panel):
    entry = await setup_panel(hass, "Somewhere")
    kitchen = ar.async_get(hass).async_get_area_by_name("Kitchen")
    await fake_panel.connect()

    hass.states.async_set(ROOM_SENSOR, "Somewhere", {"area_id": kitchen.id})
    await hass.async_block_till_done(wait_background_tasks=True)
    await wait(hass, 6)

    assert fake_panel.dashboards["current"] == 1
    assert entry


async def test_a_change_of_room_closes_an_open_detail_view(hass, fake_panel):
    hass.states.async_set("climate.hall", "heat", {"temperature": 20, "hvac_modes": ["heat"]})
    await setup_panel(hass, "Bedroom", home_tile="climate.hall")
    await fake_panel.connect()
    await move_to(hass, "not_home")
    await wait(hass, 6)
    await fake_panel.tap(1)
    assert fake_panel.detail["kind"] == "climate"

    await move_to(hass, "Kitchen")
    await wait(hass, 12)

    assert fake_panel.dashboards["current"] == 1
    assert fake_panel.detail["kind"] == ""


async def test_a_swipe_is_not_undone_while_the_room_stays_the_same(hass, fake_panel):
    await setup_panel(hass, "Kitchen")
    await fake_panel.connect()
    await fake_panel.swipe("left")  # Bedroom
    await wait(hass, 30)

    assert fake_panel.dashboards["current"] == 2


async def test_without_a_room_source_nothing_changes(hass, fake_panel):
    await setup_panel(hass, with_source=False)
    await fake_panel.connect()
    await fake_panel.swipe("left")

    assert fake_panel.status_pushes[-1]["room"] == "Home"
    assert fake_panel.dashboards["current"] == 1


async def test_pinned_is_told_to_the_panel_and_resent_on_connect(hass, fake_panel):
    await setup_panel(hass, "Bedroom")
    await fake_panel.connect()
    await fake_panel.pin()

    await fake_panel.connect()

    assert fake_panel.pinned is True


def test_a_dashboards_room_survives_reading_the_options():
    dashboards = dashboards_from_entry({}, {"dashboards": [dash("Home", LAMPS[0]), dash("K", LAMPS[1], "abc")]})

    assert dashboards[1]["room"] == "abc"
    assert dashboards[0].get("room") is None


# --- options flow ------------------------------------------------------------


async def _menu(hass, entry):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "menu"
    return result


async def _step(hass, result, step):
    return await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": step})


async def _submit(hass, result, data):
    return await hass.config_entries.options.async_configure(result["flow_id"], data)


async def test_owner_links_a_dashboard_to_a_room(hass, fake_panel):
    entry = await setup_panel(hass, None, with_source=False)
    garage = ar.async_get(hass).async_create("Garage")
    await fake_panel.connect()

    result = await _step(hass, await _menu(hass, entry), "add_dashboard")
    result = await _submit(hass, result, {"name": "Garage", "layout": "single", "room": garage.id})
    result = await _submit(hass, result, {"tile_1": LAMPS[0]})

    assert result["type"] == "create_entry"
    assert entry.options["dashboards"][-1]["room"] == garage.id


async def test_home_cannot_be_linked_to_a_room(hass):
    entry = await setup_panel(hass, None, with_source=False)

    result = await _step(hass, await _menu(hass, entry), "edit_dashboard")
    result = await _submit(hass, result, {"dashboard": "0"})

    assert "room" not in result["data_schema"].schema


async def test_owner_chooses_the_room_source_and_can_clear_it(hass, fake_panel):
    entry = await setup_panel(hass, "Kitchen", with_source=False)
    await fake_panel.connect()
    assert fake_panel.dashboards["current"] == 0

    result = await _step(hass, await _menu(hass, entry), "room_source")
    result = await _submit(hass, result, {"room_entity": ROOM_SENSOR})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert entry.options["room_entity"] == ROOM_SENSOR
    assert fake_panel.dashboards["current"] == 1

    result = await _step(hass, await _menu(hass, entry), "room_source")
    result = await _submit(hass, result, {})
    assert "room_entity" not in entry.options
