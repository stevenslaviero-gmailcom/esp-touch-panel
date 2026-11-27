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

    assert len(fake_panel.tile_pushes) == 1
    push = fake_panel.tile_pushes[0]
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
        {"panel_name": "esp-touch-panel", "entity_id": LIGHT},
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

    assert [p["is_on"] for p in fake_panel.tile_pushes] == [False, True]
    assert fake_panel.tile_pushes[-1]["value"] == "On"
    assert hass.data["esp_touch_panel"][entry.entry_id].last_acked_seq == 2


async def test_full_state_is_resent_on_every_reconnect(hass, fake_panel):
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await setup_panel(hass)

    await fake_panel.connect()
    await fake_panel.connect()  # Panel reset: it kept nothing

    assert len(fake_panel.tile_pushes) == 2
    assert fake_panel.tile_pushes[0]["is_on"] == fake_panel.tile_pushes[1]["is_on"] is True
    assert fake_panel.tile_pushes[1]["seq"] > fake_panel.tile_pushes[0]["seq"]


async def test_push_is_retried_when_panel_actions_appear_after_connect(hass, monkeypatch):
    from custom_components.esp_touch_panel import panel as panel_mod
    from tests.conftest import FakePanel

    monkeypatch.setattr(panel_mod, "CONNECT_RETRY_DELAY", 0)
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await setup_panel(hass)

    # Panel fires connected before the ESPHome integration has registered its action.
    hass.bus.async_fire("esphome.esp_touch_panel_connected", {})
    await hass.async_block_till_done()
    fake = FakePanel(hass)
    hass.bus.async_fire("esphome.esp_touch_panel_connected", {})
    await hass.async_block_till_done()

    assert len(fake.tile_pushes) >= 1


async def test_state_change_while_panel_offline_does_not_raise(hass):
    hass.states.async_set(LIGHT, "off", {"friendly_name": "Lamp"})
    await setup_panel(hass)
    hass.states.async_set(LIGHT, "on", {"friendly_name": "Lamp"})
    await hass.async_block_till_done()
