"""Seam (ticket 03): the Status bar values the integration pushes to the Panel.

Time and Wi-Fi strength are read by the Panel itself; the integration pushes the
Room name and the weather condition and temperature.
"""

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN

WEATHER = "weather.home"


async def setup_panel(hass: HomeAssistant, weather: str | None = WEATHER):
    options = {"layout": "four", "tiles": [None] * 4}
    if weather:
        options["weather"] = weather
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options=options,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_status_pushes_home_room_and_weather_with_temperature(hass, fake_panel):
    hass.states.async_set(WEATHER, "partlycloudy", {"temperature": 14.4})
    await setup_panel(hass)
    await fake_panel.connect()

    status = fake_panel.status_pushes[-1]
    assert status["room"] == "Home"  # placeholder until room detection exists
    assert status["condition"] == "partlycloudy"
    assert status["temperature"] == "14°"


async def test_weather_change_pushes_new_status(hass, fake_panel):
    hass.states.async_set(WEATHER, "sunny", {"temperature": 20})
    await setup_panel(hass)
    await fake_panel.connect()

    hass.states.async_set(WEATHER, "rainy", {"temperature": 9})
    await hass.async_block_till_done()

    status = fake_panel.status_pushes[-1]
    assert (status["condition"], status["temperature"]) == ("rainy", "9°")


async def test_no_weather_entity_pushes_empty_weather(hass, fake_panel):
    await setup_panel(hass, weather=None)
    await fake_panel.connect()

    status = fake_panel.status_pushes[-1]
    assert status["room"] == "Home"
    assert status["condition"] == ""
    assert status["temperature"] == ""


async def test_unavailable_weather_pushes_empty_weather(hass, fake_panel):
    hass.states.async_set(WEATHER, "unavailable")
    await setup_panel(hass)
    await fake_panel.connect()

    status = fake_panel.status_pushes[-1]
    assert (status["condition"], status["temperature"]) == ("", "")


async def test_weather_without_temperature_still_shows_condition(hass, fake_panel):
    hass.states.async_set(WEATHER, "fog", {})
    await setup_panel(hass)
    await fake_panel.connect()

    status = fake_panel.status_pushes[-1]
    assert (status["condition"], status["temperature"]) == ("fog", "")


async def test_options_flow_accepts_a_weather_entity(hass):
    hass.states.async_set(WEATHER, "sunny", {"temperature": 20})
    entry = await setup_panel(hass, weather=None)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"layout": "four", "weather": WEATHER}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"tile_1": "light.lamp"}
    )

    assert result["type"] == "create_entry"
    assert result["data"]["weather"] == WEATHER


async def test_panel_without_set_status_still_gets_layout_and_tiles(hass, fake_panel):
    hass.states.async_set("light.lamp", "on", {"friendly_name": "Lamp"})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options={"layout": "four", "tiles": ["light.lamp", None, None, None]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    await fake_panel.connect_old_firmware()

    assert len(fake_panel.layout_pushes) == 1
    assert fake_panel.tiles[1]["is_on"] is True
    assert fake_panel.status_pushes == []
