"""Seam (ticket 15): the Timer tile can sit on any Dashboard; the Panel is told which Tile it is.

The countdowns themselves come to the Panel from Home Assistant's voice pipeline (the voice_assistant timer
events), not through the integration: the integration only places the Tile.
"""

from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.esp_touch_panel.const import DOMAIN, TIMER_TILE
from custom_components.esp_touch_panel.layout import validate, validate_dashboards

LAMP = "light.lamp"


def dash(name, layout, tiles):
    return {"name": name, "layout": layout, "tiles": tiles}


async def setup_panel(hass, dashboards):
    hass.states.async_set(LAMP, "off", {"friendly_name": "Lamp"})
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


async def test_timer_tile_is_pushed_as_a_tile_and_the_panel_is_told_which_one(hass, fake_panel):
    await setup_panel(hass, [dash("Home", "four", [LAMP, TIMER_TILE, None, None])])
    await fake_panel.connect()

    assert fake_panel.tiles[2]["label"] == "Timers"
    assert fake_panel.tiles[2]["is_on"] is False
    assert fake_panel.timer_tile == 2


async def test_no_timer_tile_tells_the_panel_zero(hass, fake_panel):
    await setup_panel(hass, [dash("Home", "four", [LAMP, None, None, None])])
    await fake_panel.connect()

    assert fake_panel.timer_tile == 0


async def test_timer_tile_on_a_dashboard_other_than_home(hass, fake_panel):
    await setup_panel(
        hass,
        [dash("Home", "four", [LAMP, None, None, None]), dash("Kitchen", "stacked", [LAMP, TIMER_TILE])],
    )
    await fake_panel.connect()
    assert fake_panel.timer_tile == 0

    await fake_panel.swipe("left")
    assert fake_panel.timer_tile == 2

    await fake_panel.swipe("right")
    assert fake_panel.timer_tile == 0


async def test_timer_tile_can_fill_a_whole_dashboard(hass, fake_panel):
    await setup_panel(hass, [dash("Home", "single", [TIMER_TILE])])
    await fake_panel.connect()

    assert fake_panel.timer_tile == 1


async def test_tapping_the_timer_tile_does_nothing(hass, fake_panel):
    await setup_panel(hass, [dash("Home", "four", [LAMP, TIMER_TILE, None, None])])
    await fake_panel.connect()
    calls = async_mock_service(hass, "light", "toggle")

    await fake_panel.tap(2)

    assert calls == []
    assert fake_panel.detail["kind"] == ""


async def test_a_panel_without_timer_support_still_gets_its_tiles(hass, fake_panel):
    """Firmware older than ticket 15 has no set_timer_tile: its Tiles must not wait for it."""
    await setup_panel(hass, [dash("Home", "four", [LAMP, TIMER_TILE, None, None])])
    await fake_panel.connect_without_timer_tile()

    assert fake_panel.tiles[1]["label"] == "Lamp"
    assert fake_panel.dashboards == {"names": ["Home"], "current": 0}


def test_the_timer_tile_is_a_valid_tile_choice():
    assert validate("four", [TIMER_TILE, None, None, None]) is None
    assert validate_dashboards([dash("Home", "single", [TIMER_TILE])]) is None


