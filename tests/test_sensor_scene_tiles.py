"""Ticket 07: sensor Tiles show a value, scene/script Tiles run on tap."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.esp_touch_panel.const import DOMAIN

SENSOR = "sensor.living_temp"
SCENE = "scene.movie_time"
SCRIPT = "script.goodnight"
LIGHT = "light.lamp"


async def setup_panel(hass, tiles):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options={"layout": "four", "tiles": tiles},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_sensor_tile_shows_value_and_unit(hass, fake_panel):
    hass.states.async_set(SENSOR, "21.5", {"friendly_name": "Living room", "unit_of_measurement": "°C"})
    await setup_panel(hass, [SENSOR, None, None, None])
    await fake_panel.connect()

    push = fake_panel.tiles[1]
    assert push["label"] == "Living room"
    assert push["value"] == "21.5 °C"
    assert push["is_on"] is False


async def test_sensor_without_unit_shows_bare_value(hass, fake_panel):
    hass.states.async_set(SENSOR, "closed", {"friendly_name": "Door"})
    await setup_panel(hass, [SENSOR, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "closed"


async def test_sensor_tile_updates_when_the_sensor_changes(hass, fake_panel):
    hass.states.async_set(SENSOR, "21.5", {"friendly_name": "Living room", "unit_of_measurement": "°C"})
    await setup_panel(hass, [SENSOR, None, None, None])
    await fake_panel.connect()

    hass.states.async_set(SENSOR, "22.0", {"friendly_name": "Living room", "unit_of_measurement": "°C"})
    await hass.async_block_till_done()

    assert fake_panel.tiles[1]["value"] == "22.0 °C"


@pytest.mark.parametrize("entity", [SENSOR, SCENE, SCRIPT])
@pytest.mark.parametrize("state", ["unavailable", "unknown"])
async def test_unavailable_entities_show_unavailable(hass, fake_panel, entity, state):
    hass.states.async_set(entity, state, {"friendly_name": "Thing"})
    await setup_panel(hass, [entity, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "Unavailable"
    assert fake_panel.tiles[1]["is_on"] is False


async def test_missing_sensor_shows_unavailable(hass, fake_panel):
    await setup_panel(hass, [SENSOR, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "Unavailable"


async def test_sensor_tap_does_nothing(hass, fake_panel):
    hass.states.async_set(SENSOR, "21.5", {"friendly_name": "Living room"})
    calls = async_mock_service(hass, "sensor", "toggle")
    await setup_panel(hass, [SENSOR, None, None, None])
    await fake_panel.connect()

    await fake_panel.tap(1)

    assert calls == []


async def test_scene_tile_is_labelled_and_runs_on_tap(hass, fake_panel):
    hass.states.async_set(SCENE, "2024-01-01T00:00:00+00:00", {"friendly_name": "Movie time"})
    calls = async_mock_service(hass, "scene", "turn_on")
    await setup_panel(hass, [SCENE, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["label"] == "Movie time"
    assert fake_panel.tiles[1]["value"] == "Scene"
    await fake_panel.tap(1)

    assert [c.data for c in calls] == [{"entity_id": SCENE}]


async def test_script_tile_runs_on_tap(hass, fake_panel):
    hass.states.async_set(SCRIPT, "off", {"friendly_name": "Goodnight"})
    calls = async_mock_service(hass, "script", "turn_on")
    await setup_panel(hass, [SCRIPT, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "Script"
    await fake_panel.tap(1)

    assert [c.data for c in calls] == [{"entity_id": SCRIPT}]


async def test_toggle_tile_still_toggles_alongside_other_kinds(hass, fake_panel):
    hass.states.async_set(LIGHT, "off", {"friendly_name": "Lamp"})
    hass.states.async_set(SENSOR, "1", {"friendly_name": "S"})
    calls = async_mock_service(hass, "light", "toggle")
    await setup_panel(hass, [SENSOR, LIGHT, None, None])
    await fake_panel.connect()

    await fake_panel.tap(2)

    assert [c.data for c in calls] == [{"entity_id": LIGHT}]
