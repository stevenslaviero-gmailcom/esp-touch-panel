"""Ticket 37: the Touch Panel Editor's settings for the whole home (ADR 0008): Weather, Room source, Voice list.

The Voice list's clash refusals (ADR 0007) are tested in tests/test_voice_list.py through the same command.
"""

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN

GET = f"{DOMAIN}/editor/get"
SAVE = f"{DOMAIN}/editor/save_settings"
DASHBOARDS = [{"name": "Home", "layout": "four", "tiles": [None] * 4}]


async def setup_panel(hass, **options):
    entry = MockConfigEntry(
        domain=DOMAIN, title="ESP Touch Panel", data={"panel_name": "esp-touch-panel"}, options={"dashboards": DASHBOARDS, **options}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def call(hass, client, command, **fields):
    await client.send_json_auto_id({"type": command, **fields})
    reply = await client.receive_json()
    await hass.async_block_till_done(wait_background_tasks=True)
    return reply


async def test_the_editor_reads_the_settings_and_the_domain_each_takes(hass, hass_ws_client):
    await setup_panel(hass, weather="weather.home", room_entity="sensor.room")
    client = await hass_ws_client(hass)

    result = (await call(hass, client, GET))["result"]

    assert result["settings"] == {"weather": "weather.home", "room_entity": "sensor.room", "voice_list": None}
    assert result["choices"]["settings_domains"] == {"weather": "weather", "room_entity": "sensor", "voice_list": "todo"}


async def test_saving_stores_what_is_sent_keeps_the_rest_and_the_dashboards(hass, hass_ws_client):
    entry = await setup_panel(hass, weather="weather.home")
    client = await hass_ws_client(hass)

    result = (await call(hass, client, SAVE, room_entity=" sensor.room "))["result"]

    assert result == {"saved": True, "errors": {}, "details": {}}
    assert entry.options["room_entity"] == "sensor.room"
    assert entry.options["weather"] == "weather.home"
    assert entry.options["dashboards"] == DASHBOARDS


async def test_an_empty_value_clears_the_setting(hass, hass_ws_client):
    entry = await setup_panel(hass, weather="weather.home", room_entity="sensor.room")
    client = await hass_ws_client(hass)

    await call(hass, client, SAVE, weather=None, room_entity="")

    assert "weather" not in entry.options
    assert "room_entity" not in entry.options


async def test_an_entity_of_the_wrong_kind_is_refused_against_its_field_and_nothing_changes(hass, hass_ws_client):
    entry = await setup_panel(hass, weather="weather.home")
    client = await hass_ws_client(hass)

    result = (await call(hass, client, SAVE, weather="light.lamp", room_entity="sensor.room", voice_list="sensor.x"))["result"]

    assert result["saved"] is False
    assert result["errors"] == {"weather": "wrong_domain", "voice_list": "wrong_domain"}
    assert entry.options["weather"] == "weather.home"
    assert "room_entity" not in entry.options


async def test_a_user_who_is_not_an_admin_cannot_save_settings(hass, hass_ws_client, hass_read_only_access_token):
    entry = await setup_panel(hass)
    client = await hass_ws_client(hass, hass_read_only_access_token)

    reply = await call(hass, client, SAVE, weather="weather.home")

    assert reply["success"] is False
    assert "weather" not in entry.options


async def test_configure_edits_nothing_and_keeps_every_option(hass):
    entry = await setup_panel(hass, weather="weather.home", room_entity="sensor.room")

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "form"
    assert result["data_schema"].schema == {}
    result = await hass.config_entries.options.async_configure(result["flow_id"], {})

    assert result["type"] == "create_entry"
    assert dict(entry.options) == {"dashboards": DASHBOARDS, "weather": "weather.home", "room_entity": "sensor.room"}
