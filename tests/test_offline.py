"""Seam (ticket 04): drop, reconnect and the full resend.

The Panel drawing itself greyed out is firmware; what the integration owes it is to
survive the link going away (no errors, nothing queued) and to resend the complete
current state, Layout, Status bar and every Tile, whenever the Panel connects again,
whether Home Assistant or the Panel was the one that restarted.
"""

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN

WEATHER = "weather.home"


async def setup_panel(hass):
    hass.states.async_set("light.lamp", "on", {"friendly_name": "Lamp"})
    hass.states.async_set("switch.fan", "off", {"friendly_name": "Fan"})
    hass.states.async_set(WEATHER, "sunny", {"temperature": 20})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options={
            "layout": "four",
            "tiles": ["light.lamp", "switch.fan", None, None],
            "weather": WEATHER,
        },
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_reconnect_resends_layout_status_and_every_tile(hass, fake_panel):
    await setup_panel(hass)
    await fake_panel.connect()
    fake_panel.disconnect()
    fake_panel.layout_pushes.clear()
    fake_panel.status_pushes.clear()
    fake_panel.tile_pushes.clear()

    await fake_panel.connect()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert len(fake_panel.layout_pushes) == 1
    assert len(fake_panel.status_pushes) >= 1
    assert sorted(fake_panel.tiles) == [1, 2, 3, 4]


async def test_changes_while_offline_do_not_error_and_show_after_reconnect(hass, fake_panel):
    await setup_panel(hass)
    await fake_panel.connect()
    fake_panel.disconnect()

    hass.states.async_set("light.lamp", "off", {"friendly_name": "Lamp"})
    hass.states.async_set(WEATHER, "rainy", {"temperature": 7})
    await hass.async_block_till_done(wait_background_tasks=True)

    await fake_panel.connect()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.tiles[1]["is_on"] is False
    assert fake_panel.tiles[1]["value"] == "Off"
    assert fake_panel.status_pushes[-1]["condition"] == "rainy"
    assert fake_panel.status_pushes[-1]["temperature"] == "7°"


async def test_offline_panel_does_not_get_stuck_retrying(hass, fake_panel):
    """A drop in the middle of a push abandons it; the reconnect starts a clean one."""
    await setup_panel(hass)
    await fake_panel.connect()
    fake_panel.ignore_next_pushes = 2  # Panel stopped answering: acks never arrive
    hass.states.async_set("light.lamp", "off", {"friendly_name": "Lamp"})
    await hass.async_block_till_done()
    fake_panel.disconnect()

    await fake_panel.connect()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.tiles[1]["value"] == "Off"
    assert sorted(fake_panel.tiles) == [1, 2, 3, 4]


async def test_taps_work_again_after_reconnect(hass, fake_panel):
    await setup_panel(hass)
    calls = []

    async def toggle(call):
        calls.append(call.data["entity_id"])

    hass.services.async_register("switch", "toggle", toggle)
    await fake_panel.connect()
    fake_panel.disconnect()
    await fake_panel.connect()
    await hass.async_block_till_done(wait_background_tasks=True)

    await fake_panel.tap(2)

    assert calls == ["switch.fan"]


async def test_home_assistant_restart_resends_everything(hass, fake_panel):
    """HA restarts while the Panel stays up: the entry reloads and the Panel's actions re-register."""
    entry = await setup_panel(hass)
    await fake_panel.connect()
    fake_panel.tile_pushes.clear()
    fake_panel.layout_pushes.clear()

    assert await hass.config_entries.async_unload(entry.entry_id)
    fake_panel.disconnect()
    assert await hass.config_entries.async_setup(entry.entry_id)
    await fake_panel.connect()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert len(fake_panel.layout_pushes) >= 1
    assert sorted(fake_panel.tiles) == [1, 2, 3, 4]
