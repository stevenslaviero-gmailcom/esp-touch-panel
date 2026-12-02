"""Ticket 08: a climate Tile opens a Detail view for setpoint and mode."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.esp_touch_panel.const import DOMAIN
from custom_components.esp_touch_panel.layout import validate

CLIMATE = "climate.hall"
LIGHT = "light.lamp"
ATTRS = {
    "friendly_name": "Hall heating",
    "temperature": 20.0,
    "current_temperature": 18.5,
    "min_temp": 7,
    "max_temp": 30,
    "target_temp_step": 0.5,
    "hvac_modes": ["off", "heat", "auto"],
    "hvac_action": "idle",
}


async def setup_panel(hass, tiles, extra_dashboard=None):
    options = {"layout": "four", "tiles": tiles}
    if extra_dashboard:
        options = {
            "dashboards": [
                {"name": "Home", "layout": "four", "tiles": tiles},
                {"name": "Other", "layout": "four", "tiles": extra_dashboard},
            ]
        }
    entry = MockConfigEntry(
        domain=DOMAIN, title="ESP Touch Panel", data={"panel_name": "esp-touch-panel"}, options=options
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def open_detail(hass, fake_panel, state="heat", attrs=ATTRS):
    hass.states.async_set(CLIMATE, state, attrs)
    await setup_panel(hass, [CLIMATE, LIGHT, None, None])
    await fake_panel.connect()
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)


def test_climate_is_a_valid_tile_entity():
    assert validate("four", [CLIMATE, None, None, None]) is None


async def test_climate_tile_summarises_mode_and_setpoint(hass, fake_panel):
    hass.states.async_set(CLIMATE, "heat", ATTRS)
    await setup_panel(hass, [CLIMATE, None, None, None])
    await fake_panel.connect()

    tile = fake_panel.tiles[1]
    assert tile["label"] == "Hall heating"
    assert tile["value"] == "Heat 20°"
    assert tile["is_on"] is True


async def test_climate_tile_off_is_not_on(hass, fake_panel):
    hass.states.async_set(CLIMATE, "off", ATTRS)
    await setup_panel(hass, [CLIMATE, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "Off"
    assert fake_panel.tiles[1]["is_on"] is False


async def test_dashboard_is_shown_by_default(hass, fake_panel):
    hass.states.async_set(CLIMATE, "heat", ATTRS)
    await setup_panel(hass, [CLIMATE, None, None, None])
    await fake_panel.connect()

    assert fake_panel.detail["kind"] == ""


async def test_tapping_the_climate_tile_opens_its_detail_view(hass, fake_panel):
    await open_detail(hass, fake_panel)

    d = fake_panel.detail
    assert d["kind"] == "climate"
    assert d["title"] == "Hall heating"
    assert d["setpoint"] == "20"
    assert d["unit"] == "°C"
    assert d["note"] == "Now 18.5°"
    assert list(d["modes"]) == ["Off", "Heat", "Auto"]
    assert d["mode_index"] == 1


async def test_detail_view_pushes_the_arc_range_step_and_current_marker(hass, fake_panel):
    await open_detail(hass, fake_panel)

    d = fake_panel.detail
    assert (d["range_min"], d["range_max"], d["step"]) == (7, 30, 0.5)
    assert d["current"] == 18.5
    assert d["has_current"] is True


async def test_detail_view_range_falls_back_to_defaults(hass, fake_panel):
    attrs = {k: v for k, v in ATTRS.items() if k not in ("min_temp", "max_temp", "target_temp_step")}
    await open_detail(hass, fake_panel, attrs=attrs)

    d = fake_panel.detail
    assert (d["range_min"], d["range_max"], d["step"]) == (7, 35, 0.5)


async def test_action_line_follows_hvac_action_and_ring_is_active_only_while_heating(hass, fake_panel):
    await open_detail(hass, fake_panel)
    assert fake_panel.detail["status"] == "Idle"
    assert fake_panel.detail["active"] is False

    hass.states.async_set(CLIMATE, "heat", {**ATTRS, "hvac_action": "heating"})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.detail["status"] == "Heating"
    assert fake_panel.detail["active"] is True


async def test_without_hvac_action_heat_mode_below_setpoint_counts_as_heating(hass, fake_panel):
    attrs = {k: v for k, v in ATTRS.items() if k != "hvac_action"}
    await open_detail(hass, fake_panel, attrs={**attrs, "temperature": 22.0, "current_temperature": 18.5})

    assert fake_panel.detail["active"] is True


async def test_without_hvac_action_heat_mode_at_or_above_setpoint_is_not_heating(hass, fake_panel):
    attrs = {k: v for k, v in ATTRS.items() if k != "hvac_action"}
    await open_detail(hass, fake_panel, attrs={**attrs, "temperature": 18.0, "current_temperature": 18.5})

    assert fake_panel.detail["active"] is False


async def test_reported_idle_wins_over_the_inference(hass, fake_panel):
    await open_detail(hass, fake_panel, attrs={**ATTRS, "temperature": 22.0, "current_temperature": 18.5})

    assert fake_panel.detail["active"] is False


async def test_no_hvac_action_means_an_empty_action_line(hass, fake_panel):
    attrs = {k: v for k, v in ATTRS.items() if k != "hvac_action"}
    await open_detail(hass, fake_panel, attrs={**attrs, "temperature": 18.0})

    assert fake_panel.detail["status"] == ""
    assert fake_panel.detail["active"] is False


@pytest.mark.parametrize(
    ("value", "expected"),
    [("21.5", 21.5), ("21.7", 21.5), ("21.8", 22.0), ("3", 7.0), ("99", 30.0)],
)
async def test_drag_release_sets_the_snapped_clamped_setpoint_once(hass, fake_panel, value, expected):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "climate", "set_temperature")

    await fake_panel.detail_action("set", value=value)

    assert [c.data for c in calls] == [{"entity_id": CLIMATE, "temperature": expected}]


async def test_bad_drag_value_does_nothing(hass, fake_panel):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "climate", "set_temperature")

    await fake_panel.detail_action("set", value="abc")
    await fake_panel.detail_action("set")

    assert calls == []


async def test_step_buttons_build_on_a_drag_release(hass, fake_panel):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "climate", "set_temperature")

    await fake_panel.detail_action("set", value="24")
    await fake_panel.detail_action("up")

    assert [c.data["temperature"] for c in calls] == [24.0, 24.5]


async def test_tapping_a_toggle_tile_does_not_open_a_detail_view(hass, fake_panel):
    hass.states.async_set(LIGHT, "off", {"friendly_name": "Lamp"})
    async_mock_service(hass, "light", "toggle")
    await setup_panel(hass, [LIGHT, None, None, None])
    await fake_panel.connect()

    await fake_panel.tap(1)

    assert fake_panel.detail["kind"] == ""


async def test_back_returns_to_the_dashboard(hass, fake_panel):
    await open_detail(hass, fake_panel)

    await fake_panel.detail_action("back")

    assert fake_panel.detail["kind"] == ""


@pytest.mark.parametrize(("action", "expected"), [("up", 20.5), ("down", 19.5)])
async def test_setpoint_buttons_step_the_target(hass, fake_panel, action, expected):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "climate", "set_temperature")

    await fake_panel.detail_action(action)

    assert [c.data for c in calls] == [{"entity_id": CLIMATE, "temperature": expected}]


async def test_quick_taps_build_on_the_requested_setpoint(hass, fake_panel):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "climate", "set_temperature")

    await fake_panel.detail_action("up")
    await fake_panel.detail_action("up")  # before the entity has reported the first change

    assert [c.data["temperature"] for c in calls] == [20.5, 21.0]


async def test_setpoint_is_clamped_to_the_entity_limits(hass, fake_panel):
    await open_detail(hass, fake_panel, attrs={**ATTRS, "temperature": 30.0})
    calls = async_mock_service(hass, "climate", "set_temperature")

    await fake_panel.detail_action("up")

    assert [c.data["temperature"] for c in calls] == [30.0]


async def test_mode_buttons_set_the_hvac_mode(hass, fake_panel):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "climate", "set_hvac_mode")

    await fake_panel.detail_action("mode", index=2)

    assert [c.data for c in calls] == [{"entity_id": CLIMATE, "hvac_mode": "auto"}]


async def test_bad_mode_index_does_nothing(hass, fake_panel):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "climate", "set_hvac_mode")

    await fake_panel.detail_action("mode", index=9)

    assert calls == []


async def test_controls_do_nothing_when_no_detail_view_is_open(hass, fake_panel):
    hass.states.async_set(CLIMATE, "heat", ATTRS)
    calls = async_mock_service(hass, "climate", "set_temperature")
    await setup_panel(hass, [CLIMATE, None, None, None])
    await fake_panel.connect()

    await fake_panel.detail_action("up")

    assert calls == []


async def test_state_changed_elsewhere_updates_the_open_detail_view(hass, fake_panel):
    await open_detail(hass, fake_panel)

    hass.states.async_set(CLIMATE, "auto", {**ATTRS, "temperature": 22.5, "current_temperature": 21})
    await hass.async_block_till_done(wait_background_tasks=True)

    d = fake_panel.detail
    assert d["kind"] == "climate"
    assert d["setpoint"] == "22.5"
    assert d["note"] == "Now 21°"
    assert d["mode_index"] == 2


async def test_unavailable_entity_shows_no_controls_but_can_be_left(hass, fake_panel):
    await open_detail(hass, fake_panel)

    hass.states.async_set(CLIMATE, "unavailable", {"friendly_name": "Hall heating"})
    await hass.async_block_till_done(wait_background_tasks=True)

    d = fake_panel.detail
    assert d["kind"] == "climate"
    assert d["status"] == "Unavailable"
    assert d["range_min"] == d["range_max"]
    assert d["setpoint"] == ""
    assert list(d["modes"]) == []
    await fake_panel.detail_action("back")
    assert fake_panel.detail["kind"] == ""


async def test_entity_without_single_target_hides_the_setpoint(hass, fake_panel):
    attrs = {k: v for k, v in ATTRS.items() if k != "temperature"}
    await open_detail(hass, fake_panel, attrs=attrs)

    assert fake_panel.detail["setpoint"] == ""


async def test_swipes_and_tile_taps_are_ignored_while_a_detail_view_is_open(hass, fake_panel):
    hass.states.async_set(CLIMATE, "heat", ATTRS)
    hass.states.async_set(LIGHT, "off", {"friendly_name": "Lamp"})
    calls = async_mock_service(hass, "light", "toggle")
    await setup_panel(hass, [CLIMATE, LIGHT, None, None], extra_dashboard=[LIGHT, None, None, None])
    await fake_panel.connect()
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)

    await fake_panel.swipe("left")
    await fake_panel.tap(2)

    assert fake_panel.dashboards["current"] == 0
    assert calls == []
    assert fake_panel.detail["kind"] == "climate"


async def test_reconnect_resends_the_open_detail_view(hass, fake_panel):
    await open_detail(hass, fake_panel)

    await fake_panel.connect()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.detail["kind"] == "climate"


async def test_old_firmware_without_set_detail_still_gets_tiles(hass, fake_panel):
    hass.states.async_set(CLIMATE, "heat", ATTRS)
    await setup_panel(hass, [CLIMATE, None, None, None])
    await fake_panel.connect_old_firmware()

    assert fake_panel.tiles[1]["label"] == "Hall heating"
