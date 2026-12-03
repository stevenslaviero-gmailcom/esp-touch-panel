"""Ticket 09: a media player Tile opens a Detail view with album art, playback and volume."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.esp_touch_panel.const import DOMAIN
from custom_components.esp_touch_panel.layout import validate

MEDIA = "media_player.lounge"
# Features: pause 1, volume set 4, previous 16, next 32, turn on 128, turn off 256, play 16384.
MEDIA_FEATURES = 1 + 4 + 16 + 32 + 128 + 256 + 16384
MEDIA_ATTRS = {
    "friendly_name": "Lounge speaker",
    "volume_level": 0.35,
    "media_title": "Blue in Green",
    "media_artist": "Miles Davis",
    "supported_features": MEDIA_FEATURES,
}


async def open_detail(hass, fake_panel, entity, state, attrs):
    hass.states.async_set(entity, state, attrs)
    entry = MockConfigEntry(
        domain=DOMAIN, title="ESP Touch Panel", data={"panel_name": "esp-touch-panel"},
        options={"layout": "four", "tiles": [entity, None, None, None]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    await fake_panel.connect()
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)


async def refresh(hass, entity, state, attrs):
    hass.states.async_set(entity, state, attrs)
    await hass.async_block_till_done(wait_background_tasks=True)


def test_media_player_is_a_valid_tile_entity():
    assert validate("four", [MEDIA, None, None, None]) is None


# ---- media player ----

@pytest.mark.parametrize(
    ("state", "value", "is_on"),
    [("playing", "Playing", True), ("paused", "Paused", True), ("idle", "Idle", True), ("off", "Off", False)],
)
async def test_media_player_tile_shows_its_state(hass, fake_panel, state, value, is_on):
    hass.states.async_set(MEDIA, state, MEDIA_ATTRS)
    entry = MockConfigEntry(
        domain=DOMAIN, title="t", data={"panel_name": "esp-touch-panel"},
        options={"layout": "four", "tiles": [MEDIA, None, None, None]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == value
    assert fake_panel.tiles[1]["is_on"] is is_on


async def test_tapping_a_media_player_tile_opens_its_detail_view(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", MEDIA_ATTRS)

    d = fake_panel.detail
    assert d["kind"] == "media_player"
    assert d["title"] == "Lounge speaker"
    assert d["status"] == "Playing"
    assert d["note"] == "Blue in Green - Miles Davis"
    assert d["setpoint"] == "35"
    assert d["unit"] == "%"
    assert (d["range_min"], d["range_max"], d["step"]) == (0, 100, 1)
    assert d["active"] is True
    assert list(d["modes"]) == ["Prev", "Pause", "Next"]
    assert d["mode_index"] == 1


async def test_paused_player_offers_play_and_is_not_highlighted(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "paused", MEDIA_ATTRS)

    assert list(fake_panel.detail["modes"]) == ["Prev", "Play", "Next"]
    assert fake_panel.detail["mode_index"] == -1
    assert fake_panel.detail["active"] is False


async def test_what_is_playing_copes_with_missing_title_or_artist(hass, fake_panel):
    attrs = {k: v for k, v in MEDIA_ATTRS.items() if k != "media_artist"}
    await open_detail(hass, fake_panel, MEDIA, "playing", attrs)
    assert fake_panel.detail["note"] == "Blue in Green"

    await refresh(hass, MEDIA, "playing", {k: v for k, v in attrs.items() if k != "media_title"})
    assert fake_panel.detail["note"] == ""


async def test_player_buttons_follow_the_supported_features(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", {**MEDIA_ATTRS, "supported_features": 1 + 4})

    assert list(fake_panel.detail["modes"]) == ["Pause"]


async def test_player_without_volume_has_no_ring(hass, fake_panel):
    attrs = {k: v for k, v in MEDIA_ATTRS.items() if k != "volume_level"}
    await open_detail(hass, fake_panel, MEDIA, "playing", attrs)

    assert fake_panel.detail["setpoint"] == ""


@pytest.mark.parametrize(
    ("state", "index", "service"),
    [
        ("playing", 0, "media_previous_track"),
        ("playing", 1, "media_pause"),
        ("playing", 2, "media_next_track"),
        ("paused", 1, "media_play"),
    ],
)
async def test_player_buttons_call_their_services(hass, fake_panel, state, index, service):
    await open_detail(hass, fake_panel, MEDIA, state, MEDIA_ATTRS)
    calls = async_mock_service(hass, "media_player", service)

    await fake_panel.detail_action("mode", index=index)

    assert [c.data for c in calls] == [{"entity_id": MEDIA}]


@pytest.mark.parametrize(("value", "expected"), [("60", 0.6), ("0", 0.0), ("101", 1.0), ("12.4", 0.12)])
async def test_volume_drag_release_sets_the_level_once(hass, fake_panel, value, expected):
    await open_detail(hass, fake_panel, MEDIA, "playing", MEDIA_ATTRS)
    calls = async_mock_service(hass, "media_player", "volume_set")

    await fake_panel.detail_action("set", value=value)

    assert [c.data for c in calls] == [{"entity_id": MEDIA, "volume_level": expected}]


async def test_volume_step_buttons_move_by_five_and_build_on_each_other(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", MEDIA_ATTRS)
    calls = async_mock_service(hass, "media_player", "volume_set")

    await fake_panel.detail_action("up")
    await fake_panel.detail_action("up")
    await fake_panel.detail_action("down")

    assert [c.data["volume_level"] for c in calls] == [0.4, 0.45, 0.4]


async def test_player_state_changed_elsewhere_updates_the_open_detail_view(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", MEDIA_ATTRS)

    await refresh(
        hass, MEDIA, "paused", {**MEDIA_ATTRS, "volume_level": 0.5, "media_title": "So What"}
    )

    d = fake_panel.detail
    assert d["status"] == "Paused"
    assert d["setpoint"] == "50"
    assert d["note"] == "So What - Miles Davis"
    assert list(d["modes"]) == ["Prev", "Play", "Next"]


async def test_player_that_is_off_offers_only_turn_on(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "off", MEDIA_ATTRS)

    d = fake_panel.detail
    assert d["status"] == "Off"
    assert d["setpoint"] == ""
    assert list(d["modes"]) == ["Turn on"]
    calls = async_mock_service(hass, "media_player", "turn_on")
    await fake_panel.detail_action("mode", index=0)
    assert [c.data for c in calls] == [{"entity_id": MEDIA}]


async def test_unavailable_player_shows_no_controls(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", MEDIA_ATTRS)

    await refresh(hass, MEDIA, "unavailable", {"friendly_name": "Lounge speaker"})

    assert fake_panel.detail["status"] == "Unavailable"
    assert list(fake_panel.detail["modes"]) == []


async def test_opening_a_detail_view_forgets_a_volume_requested_earlier(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", MEDIA_ATTRS)
    calls = async_mock_service(hass, "media_player", "volume_set")
    await fake_panel.detail_action("up")  # the player never reports the change
    await fake_panel.detail_action("back")
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)

    await fake_panel.detail_action("up")

    assert [c.data["volume_level"] for c in calls] == [0.4, 0.4]


# ---- album art ----

ART_PATH = "/api/media_player_proxy/media_player.lounge?token=abc&cache=1"
INTERNAL = "http://ha.local:8123"


@pytest.fixture(autouse=True)
def _internal_url(hass):
    hass.config.internal_url = INTERNAL


async def test_album_art_url_is_pushed_in_full_from_the_entity_picture(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", {**MEDIA_ATTRS, "entity_picture": ART_PATH})

    assert fake_panel.detail["art"] == INTERNAL + ART_PATH


async def test_a_local_picture_is_preferred_over_the_remote_one(hass, fake_panel):
    attrs = {**MEDIA_ATTRS, "entity_picture": "https://cdn.example/x.jpg", "entity_picture_local": ART_PATH}
    await open_detail(hass, fake_panel, MEDIA, "playing", attrs)

    assert fake_panel.detail["art"] == INTERNAL + ART_PATH


async def test_an_absolute_picture_url_is_pushed_as_it_is(hass, fake_panel):
    await open_detail(
        hass, fake_panel, MEDIA, "playing", {**MEDIA_ATTRS, "entity_picture": "http://cdn.example/x.jpg"}
    )

    assert fake_panel.detail["art"] == "http://cdn.example/x.jpg"


async def test_no_picture_means_an_empty_art_url(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", MEDIA_ATTRS)

    assert fake_panel.detail["art"] == ""


async def test_no_internal_url_means_no_art_for_a_relative_picture(hass, fake_panel):
    hass.config.internal_url = None
    hass.config.external_url = None
    await open_detail(hass, fake_panel, MEDIA, "playing", {**MEDIA_ATTRS, "entity_picture": ART_PATH})

    assert fake_panel.detail["art"] == ""


async def test_a_new_track_pushes_the_new_artwork(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", {**MEDIA_ATTRS, "entity_picture": ART_PATH})
    new_path = ART_PATH.replace("cache=1", "cache=2")

    await refresh(hass, MEDIA, "playing", {**MEDIA_ATTRS, "entity_picture": new_path})

    assert fake_panel.detail["art"] == INTERNAL + new_path


async def test_a_player_that_is_off_or_unavailable_pushes_no_art(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", {**MEDIA_ATTRS, "entity_picture": ART_PATH})

    await refresh(hass, MEDIA, "off", {**MEDIA_ATTRS, "entity_picture": ART_PATH})
    assert fake_panel.detail["art"] == ""

    await refresh(hass, MEDIA, "unavailable", {"friendly_name": "Lounge speaker"})
    assert fake_panel.detail["art"] == ""


async def test_the_dashboard_push_carries_an_empty_art_url(hass, fake_panel):
    await open_detail(hass, fake_panel, MEDIA, "playing", {**MEDIA_ATTRS, "entity_picture": ART_PATH})

    await fake_panel.detail_action("back")

    assert fake_panel.detail["kind"] == ""
    assert fake_panel.detail["art"] == ""
