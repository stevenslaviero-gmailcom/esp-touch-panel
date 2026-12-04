"""Ticket 09: a media player Tile opens a Detail view with album art, playback and volume."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.esp_touch_panel.const import DOMAIN
from custom_components.esp_touch_panel.layout import validate

MEDIA = "media_player.lounge"
# Features: pause 1, volume set 4, previous 16, next 32, turn on 128, turn off 256, play 16384.
FEATURES = 1 + 4 + 16 + 32 + 128 + 256 + 16384
ATTRS = {
    "friendly_name": "Lounge speaker",
    "volume_level": 0.35,
    "media_title": "Blue in Green",
    "media_artist": "Miles Davis",
    "supported_features": FEATURES,
}


async def setup_panel(hass, fake_panel, state="playing", attrs=ATTRS):
    hass.states.async_set(MEDIA, state, attrs)
    entry = MockConfigEntry(
        domain=DOMAIN, title="ESP Touch Panel", data={"panel_name": "esp-touch-panel"},
        options={"layout": "four", "tiles": [MEDIA, None, None, None]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    await fake_panel.connect()


async def open_detail(hass, fake_panel, state="playing", attrs=ATTRS):
    await setup_panel(hass, fake_panel, state, attrs)
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)


async def refresh(hass, state, attrs):
    hass.states.async_set(MEDIA, state, attrs)
    await hass.async_block_till_done(wait_background_tasks=True)


def test_a_media_player_can_be_a_tile():
    assert validate("four", [MEDIA, None, None, None]) is None


@pytest.mark.parametrize(
    ("state", "value", "is_on"),
    [("playing", "Playing", True), ("paused", "Paused", True), ("off", "Off", False)],
)
async def test_the_tile_shows_the_player_state(hass, fake_panel, state, value, is_on):
    await setup_panel(hass, fake_panel, state)

    assert fake_panel.tiles[1]["value"] == value
    assert fake_panel.tiles[1]["is_on"] is is_on


async def test_tapping_the_tile_opens_a_media_detail_view(hass, fake_panel):
    await open_detail(hass, fake_panel)

    d = fake_panel.detail
    assert (d["kind"], d["title"], d["status"], d["active"]) == ("media_player", "Lounge speaker", "Playing", True)


async def test_the_detail_view_says_what_is_playing_and_how_loud(hass, fake_panel):
    await open_detail(hass, fake_panel)

    d = fake_panel.detail
    assert (d["track"], d["artist"]) == ("Blue in Green", "Miles Davis")
    assert (d["setpoint"], d["unit"], d["range_min"], d["range_max"], d["step"]) == ("35", "%", 0, 100, 1)


async def test_what_is_playing_copes_with_a_missing_title_or_artist(hass, fake_panel):
    await open_detail(hass, fake_panel, attrs={k: v for k, v in ATTRS.items() if k != "media_artist"})
    assert (fake_panel.detail["track"], fake_panel.detail["artist"]) == ("Blue in Green", "")

    await refresh(hass, "playing", {k: v for k, v in ATTRS.items() if k not in ("media_artist", "media_title")})
    assert (fake_panel.detail["track"], fake_panel.detail["artist"]) == ("", "")


async def test_a_player_without_volume_has_no_ring(hass, fake_panel):
    await open_detail(hass, fake_panel, attrs={k: v for k, v in ATTRS.items() if k != "volume_level"})

    assert fake_panel.detail["setpoint"] == ""


async def test_a_change_made_elsewhere_updates_the_open_view(hass, fake_panel):
    await open_detail(hass, fake_panel)

    await refresh(hass, "paused", {**ATTRS, "volume_level": 0.5, "media_title": "So What"})

    d = fake_panel.detail
    assert (d["status"], d["setpoint"], d["track"], d["artist"]) == ("Paused", "50", "So What", "Miles Davis")


async def test_an_unavailable_player_shows_no_controls(hass, fake_panel):
    await open_detail(hass, fake_panel)

    await refresh(hass, "unavailable", {"friendly_name": "Lounge speaker"})

    assert fake_panel.detail["status"] == "Unavailable"
    assert list(fake_panel.detail["modes"]) == []


async def test_the_buttons_follow_what_the_player_supports(hass, fake_panel):
    await open_detail(hass, fake_panel)
    d = fake_panel.detail
    assert (list(d["modes"]), d["mode_index"]) == (["Prev", "Pause", "Next"], 1)

    await refresh(hass, "paused", ATTRS)
    d = fake_panel.detail
    assert (list(d["modes"]), d["mode_index"]) == (["Prev", "Play", "Next"], -1)

    await refresh(hass, "playing", {**ATTRS, "supported_features": 1 + 4})
    assert list(fake_panel.detail["modes"]) == ["Pause"]


async def test_an_off_player_offers_only_turn_on_and_no_ring(hass, fake_panel):
    await open_detail(hass, fake_panel, "off")

    d = fake_panel.detail
    assert (d["status"], d["setpoint"], list(d["modes"])) == ("Off", "", ["Turn on"])
    calls = async_mock_service(hass, "media_player", "turn_on")
    await fake_panel.detail_action("mode", index=0)
    assert [c.data for c in calls] == [{"entity_id": MEDIA}]


@pytest.mark.parametrize(
    ("state", "index", "service"),
    [
        ("playing", 0, "media_previous_track"),
        ("playing", 1, "media_pause"),
        ("playing", 2, "media_next_track"),
        ("paused", 1, "media_play"),
    ],
)
async def test_the_buttons_call_their_services(hass, fake_panel, state, index, service):
    await open_detail(hass, fake_panel, state)
    calls = async_mock_service(hass, "media_player", service)

    await fake_panel.detail_action("mode", index=index)

    assert [c.data for c in calls] == [{"entity_id": MEDIA}]


@pytest.mark.parametrize(("value", "expected"), [("60", 0.6), ("0", 0.0), ("101", 1.0), ("12.4", 0.12)])
async def test_releasing_the_ring_sets_the_volume_once(hass, fake_panel, value, expected):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "media_player", "volume_set")

    await fake_panel.detail_action("set", value=value)

    assert [c.data for c in calls] == [{"entity_id": MEDIA, "volume_level": expected}]


async def test_minus_and_plus_move_the_volume_by_five_and_build_on_each_other(hass, fake_panel):
    await open_detail(hass, fake_panel)
    calls = async_mock_service(hass, "media_player", "volume_set")

    for action in ("up", "up", "down"):
        await fake_panel.detail_action(action)

    assert [c.data["volume_level"] for c in calls] == [0.4, 0.45, 0.4]


async def test_a_reopened_view_forgets_a_volume_requested_earlier(hass, fake_panel):
    await open_detail(hass, fake_panel)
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


async def art_for(hass, fake_panel, **picture):
    await open_detail(hass, fake_panel, attrs={**ATTRS, **picture})
    return fake_panel.detail["art"]


async def test_a_relative_picture_gets_the_internal_url_in_front(hass, fake_panel):
    assert await art_for(hass, fake_panel, entity_picture=ART_PATH) == INTERNAL + ART_PATH


async def test_a_local_picture_is_preferred_over_the_remote_one(hass, fake_panel):
    art = await art_for(hass, fake_panel, entity_picture="https://cdn.example/x.jpg", entity_picture_local=ART_PATH)
    assert art == INTERNAL + ART_PATH


async def test_an_absolute_picture_url_is_pushed_as_it_is(hass, fake_panel):
    assert await art_for(hass, fake_panel, entity_picture="http://cdn.example/x.jpg") == "http://cdn.example/x.jpg"


async def test_no_picture_means_no_art(hass, fake_panel):
    assert await art_for(hass, fake_panel) == ""


async def test_a_relative_picture_without_an_internal_url_means_no_art(hass, fake_panel):
    hass.config.internal_url = None
    hass.config.external_url = None
    assert await art_for(hass, fake_panel, entity_picture=ART_PATH) == ""


async def test_a_new_track_pushes_the_new_artwork(hass, fake_panel):
    await art_for(hass, fake_panel, entity_picture=ART_PATH)

    await refresh(hass, "playing", {**ATTRS, "entity_picture": ART_PATH.replace("cache=1", "cache=2")})

    assert fake_panel.detail["art"] == INTERNAL + ART_PATH.replace("cache=1", "cache=2")


async def test_an_off_or_unavailable_player_pushes_no_art(hass, fake_panel):
    await art_for(hass, fake_panel, entity_picture=ART_PATH)

    await refresh(hass, "off", {**ATTRS, "entity_picture": ART_PATH})
    assert fake_panel.detail["art"] == ""
    await refresh(hass, "unavailable", {"friendly_name": "Lounge speaker"})
    assert fake_panel.detail["art"] == ""


async def test_going_back_to_the_dashboard_pushes_no_art(hass, fake_panel):
    await art_for(hass, fake_panel, entity_picture=ART_PATH)

    await fake_panel.detail_action("back")

    assert (fake_panel.detail["kind"], fake_panel.detail["art"]) == ("", "")


@pytest.mark.parametrize(("level", "action", "expected"), [(1.0, "up", 1.0), (0.0, "down", 0.0)])
async def test_stepping_stops_at_the_ends_of_the_range(hass, fake_panel, level, action, expected):
    await open_detail(hass, fake_panel, attrs={**ATTRS, "volume_level": level})
    calls = async_mock_service(hass, "media_player", "volume_set")

    await fake_panel.detail_action(action)

    assert [c.data["volume_level"] for c in calls] == [expected]


# ---- track position and seeking ----

from datetime import timedelta  # noqa: E402

from homeassistant.util import dt as dt_util  # noqa: E402

SEEK = 2
TRACK = {"media_duration": 527, "media_position": 18}


async def test_a_paused_track_pushes_its_position_and_length_as_they_are(hass, fake_panel):
    await open_detail(
        hass, fake_panel, "paused", {**ATTRS, **TRACK, "media_position_updated_at": dt_util.utcnow() - timedelta(seconds=60)}
    )

    assert (fake_panel.detail["position"], fake_panel.detail["duration"]) == (18, 527)


async def test_a_playing_track_pushes_the_position_it_has_reached_now(hass, fake_panel):
    attrs = {**ATTRS, **TRACK, "media_position_updated_at": dt_util.utcnow() - timedelta(seconds=40)}
    await open_detail(hass, fake_panel, "playing", attrs)

    assert fake_panel.detail["position"] == pytest.approx(58, abs=2)


async def test_the_position_never_runs_past_the_end(hass, fake_panel):
    attrs = {**ATTRS, **TRACK, "media_position_updated_at": dt_util.utcnow() - timedelta(hours=1)}
    await open_detail(hass, fake_panel, "playing", attrs)

    assert fake_panel.detail["position"] == 527


@pytest.mark.parametrize("attrs", [{}, {"media_duration": 0}, {"media_position": 5}])
async def test_without_a_known_length_there_is_no_bar(hass, fake_panel, attrs):
    await open_detail(hass, fake_panel, "playing", {**ATTRS, **attrs})

    assert (fake_panel.detail["position"], fake_panel.detail["duration"]) == (0, 0)


async def test_the_bar_is_seekable_only_if_the_player_can_seek(hass, fake_panel):
    await open_detail(hass, fake_panel, "playing", {**ATTRS, **TRACK, "supported_features": FEATURES | SEEK})
    assert fake_panel.detail["seekable"] is True

    await refresh(hass, "playing", {**ATTRS, **TRACK, "supported_features": FEATURES})
    assert fake_panel.detail["seekable"] is False


@pytest.mark.parametrize(("value", "expected"), [("120", 120.0), ("-5", 0.0), ("9999", 527.0), ("bad", None)])
async def test_seeking_calls_media_seek_within_the_track(hass, fake_panel, value, expected):
    await open_detail(hass, fake_panel, "playing", {**ATTRS, **TRACK, "supported_features": FEATURES | SEEK})
    calls = async_mock_service(hass, "media_player", "media_seek")

    await fake_panel.detail_action("seek", value=value)

    assert [c.data for c in calls] == ([] if expected is None else [{"entity_id": MEDIA, "seek_position": expected}])


async def test_seeking_is_ignored_when_the_player_cannot_seek(hass, fake_panel):
    await open_detail(hass, fake_panel, "playing", {**ATTRS, **TRACK, "supported_features": FEATURES})
    calls = async_mock_service(hass, "media_player", "media_seek")

    await fake_panel.detail_action("seek", value="120")

    assert calls == []
