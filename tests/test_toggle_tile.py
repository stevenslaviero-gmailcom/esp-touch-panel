from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN

LIGHT = "light.lamp"


async def setup_panel(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel", "entity_id": LIGHT},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_connect_pushes_tile_for_entity_state(hass, fake_panel):
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await setup_panel(hass)
    await fake_panel.connect()

    assert len(fake_panel.layout_pushes) == 1
    push = fake_panel.tiles[1]
    assert push["index"] == 1
    assert push["label"] == "Lamp"
    assert push["value"] == "On"
    assert push["is_on"] is True


async def test_adding_a_panel_creates_a_device_entry(hass, fake_panel):
    from homeassistant.helpers import device_registry as dr

    hass.states.async_set(LIGHT, "off", {"friendly_name": "Lamp"})
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {"panel_name": "esp-touch-panel"},
    )
    await hass.async_block_till_done()

    assert result["type"] == "create_entry"
    device = dr.async_get(hass).async_get_device(
        identifiers={(DOMAIN, "esp-touch-panel")}
    )
    assert device is not None


async def test_tap_calls_toggle_on_the_entity(hass, fake_panel):
    from pytest_homeassistant_custom_component.common import async_mock_service

    hass.states.async_set(LIGHT, "off", {"friendly_name": "Lamp"})
    calls = async_mock_service(hass, "light", "toggle")
    await setup_panel(hass)
    await fake_panel.connect()

    await fake_panel.tap(1)

    assert [c.data for c in calls] == [{"entity_id": LIGHT}]


async def test_entity_change_pushes_new_state_and_panel_acks(hass, fake_panel):
    hass.states.async_set(LIGHT, "off", {"friendly_name": "Lamp"})
    entry = await setup_panel(hass)
    await fake_panel.connect()

    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await hass.async_block_till_done()

    tile_1 = [p for p in fake_panel.tile_pushes if p["index"] == 1]
    assert [p["is_on"] for p in tile_1] == [False, True]
    assert tile_1[-1]["value"] == "On"
    last_seq = max(p["seq"] for p in [*fake_panel.tile_pushes, *fake_panel.dashboard_pushes, *fake_panel.detail_pushes])
    assert hass.data["esp_touch_panel"][entry.entry_id].last_acked_seq == last_seq


async def test_full_state_is_resent_on_every_reconnect(hass, fake_panel):
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await setup_panel(hass)

    await fake_panel.connect()
    await fake_panel.connect()  # Panel reset: it kept nothing

    assert len(fake_panel.layout_pushes) == 2
    first, second = (p for p in fake_panel.tile_pushes if p["index"] == 1)
    assert first["is_on"] == second["is_on"] is True
    assert second["seq"] > first["seq"]


async def test_panel_already_connected_when_integration_starts_gets_a_push(hass, fake_panel):
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await fake_panel.connect()
    await setup_panel(hass)

    assert len(fake_panel.layout_pushes) == 1


async def test_state_change_while_panel_offline_does_not_raise(hass):
    hass.states.async_set(LIGHT, "off", {"friendly_name": "Lamp"})
    await setup_panel(hass)
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await hass.async_block_till_done()


async def test_push_is_resent_until_the_panel_acks(hass, fake_panel, monkeypatch):
    from custom_components.esp_touch_panel import panel as panel_mod

    monkeypatch.setattr(panel_mod, "ACK_TIMEOUT", 0.01)
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await setup_panel(hass)
    fake_panel.ignore_next_pushes = 2  # Panel ignores the first two actions it is sent

    await fake_panel.connect()
    await hass.async_block_till_done(wait_background_tasks=True)

    assert len(fake_panel.layout_pushes) == 1
    assert fake_panel.tiles[1]["is_on"] is True


async def test_panel_asking_for_state_gets_a_push(hass, fake_panel):
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await setup_panel(hass)
    await fake_panel.connect()
    await hass.async_block_till_done(wait_background_tasks=True)
    fake_panel.layout_pushes.clear()  # the Panel lost that push: it still has no state
    fake_panel.tile_pushes.clear()

    await fake_panel.ask_for_state()

    assert len(fake_panel.layout_pushes) == 1
    assert fake_panel.tiles[1]["is_on"] is True


async def test_the_panel_name_is_stored_trimmed_and_in_lower_case(hass):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"panel_name": "  ESP-Touch-Panel "})
    await hass.async_block_till_done()

    assert result["data"]["panel_name"] == "esp-touch-panel"
    assert result["title"] == "esp-touch-panel"
