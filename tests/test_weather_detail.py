"""Ticket 10: a weather Tile opens a Detail view with the forecast."""

import pytest
from homeassistant.core import ServiceCall, SupportsResponse
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN
from custom_components.esp_touch_panel.layout import validate

WEATHER = "weather.home"
ATTRS = {"friendly_name": "Home weather", "temperature": 12.4, "humidity": 80}
FORECAST = [
    {"datetime": "2026-12-07T12:00:00+00:00", "condition": "rainy", "temperature": 14.0, "templow": 8.2},
    {"datetime": "2026-12-08T12:00:00+00:00", "condition": "partlycloudy", "temperature": 11.0, "templow": 5.0},
    {"datetime": "2026-12-09T12:00:00+00:00", "condition": "sunny", "temperature": 9.0},
]


def register_forecast(hass, forecast=FORECAST, fail=False):
    """Home Assistant's forecast action: returns the forecast keyed by entity."""

    async def get_forecasts(call: ServiceCall):
        if fail:
            raise ValueError("this entity does not support daily forecasts")
        return {WEATHER: {"forecast": forecast}}

    hass.services.async_register("weather", "get_forecasts", get_forecasts, supports_response=SupportsResponse.ONLY)


async def setup_panel(hass, tiles, weather=None):
    options = {"layout": "four", "tiles": tiles}
    if weather:
        options["weather"] = weather
    entry = MockConfigEntry(
        domain=DOMAIN, title="ESP Touch Panel", data={"panel_name": "esp-touch-panel"}, options=options
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def open_detail(hass, fake_panel, state="rainy", attrs=ATTRS, **kw):
    hass.states.async_set(WEATHER, state, attrs)
    await setup_panel(hass, [WEATHER, None, None, None], **kw)
    await fake_panel.connect()
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)


def test_weather_is_a_valid_tile_entity():
    assert validate("four", [WEATHER, None, None, None]) is None


async def test_weather_tile_shows_conditions_and_temperature(hass, fake_panel):
    hass.states.async_set(WEATHER, "partlycloudy", ATTRS)
    await setup_panel(hass, [WEATHER, None, None, None])
    await fake_panel.connect()

    tile = fake_panel.tiles[1]
    assert tile["label"] == "Home weather"
    assert tile["value"] == "Partly cloudy 12°"


async def test_weather_tile_without_a_temperature_shows_only_the_condition(hass, fake_panel):
    hass.states.async_set(WEATHER, "sunny", {"friendly_name": "Home weather"})
    await setup_panel(hass, [WEATHER, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "Sunny"


async def test_weather_tile_unavailable(hass, fake_panel):
    hass.states.async_set(WEATHER, "unavailable", ATTRS)
    await setup_panel(hass, [WEATHER, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "Unavailable"


async def test_tapping_the_weather_tile_opens_the_forecast_view(hass, fake_panel):
    register_forecast(hass)
    await open_detail(hass, fake_panel)

    d = fake_panel.detail
    assert d["kind"] == "weather"
    assert d["title"] == "Home weather"
    assert d["status"] == "Rainy"
    assert d["setpoint"] == "12.4"
    assert d["unit"] == "°C"
    assert list(d["forecast"]) == ["Mon  Rainy  14° / 8°", "Tue  Partly cloudy  11° / 5°", "Wed  Sunny  9°"]


async def test_forecast_is_limited_to_five_days(hass, fake_panel):
    register_forecast(hass, forecast=[{**FORECAST[0], "datetime": f"2026-12-{7 + i:02d}T12:00:00+00:00"} for i in range(8)])
    await open_detail(hass, fake_panel)

    assert len(fake_panel.detail["forecast"]) == 5


async def test_a_way_back_closes_the_forecast_view(hass, fake_panel):
    register_forecast(hass)
    await open_detail(hass, fake_panel)

    await fake_panel.detail_action("back")

    assert fake_panel.detail["kind"] == ""


async def test_forecast_falls_back_to_the_entity_attribute(hass, fake_panel):
    register_forecast(hass, fail=True)
    await open_detail(hass, fake_panel, attrs={**ATTRS, "forecast": FORECAST[:1]})

    assert list(fake_panel.detail["forecast"]) == ["Mon  Rainy  14° / 8°"]


async def test_no_forecast_available_still_shows_current_conditions(hass, fake_panel):
    await open_detail(hass, fake_panel)  # no forecast action registered, no attribute

    d = fake_panel.detail
    assert d["kind"] == "weather"
    assert d["status"] == "Rainy"
    assert list(d["forecast"]) == []


async def test_unavailable_weather_entity_shows_unavailable(hass, fake_panel):
    register_forecast(hass)
    await open_detail(hass, fake_panel, state="unavailable")

    d = fake_panel.detail
    assert d["status"] == "Unavailable"
    assert list(d["forecast"]) == []


async def test_open_view_follows_the_weather_entity(hass, fake_panel):
    register_forecast(hass)
    await open_detail(hass, fake_panel)

    hass.states.async_set(WEATHER, "sunny", {**ATTRS, "temperature": 15})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.detail["status"] == "Sunny"
    assert fake_panel.detail["setpoint"] == "15"


async def test_status_bar_and_tile_can_use_the_same_weather_entity(hass, fake_panel):
    register_forecast(hass)
    await open_detail(hass, fake_panel, weather=WEATHER)

    assert fake_panel.status_pushes[-1]["condition"] == "rainy"
    assert fake_panel.status_pushes[-1]["temperature"] == "12°"
    assert fake_panel.tiles[1]["value"] == "Rainy 12°"

    hass.states.async_set(WEATHER, "snowy", {**ATTRS, "temperature": -1})
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.status_pushes[-1]["condition"] == "snowy"
    assert fake_panel.tiles[1]["value"] == "Snowy -1°"
    assert fake_panel.detail["status"] == "Snowy"


async def test_forecast_view_carries_the_raw_condition_for_the_background(hass, fake_panel):
    register_forecast(hass)
    await open_detail(hass, fake_panel, state="partlycloudy")

    assert fake_panel.detail["condition"] == "partlycloudy"


async def test_other_views_have_no_condition(hass, fake_panel):
    hass.states.async_set("climate.hall", "heat", {"temperature": 20})
    await setup_panel(hass, ["climate.hall", None, None, None])
    await fake_panel.connect()
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.detail["condition"] == ""
