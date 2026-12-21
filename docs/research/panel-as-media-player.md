# Panel as a media player (cast target)

Researched 2026-12-03. Local source = ESPHome 2026.11.1 at `.venv-esphome/lib/python3.13/site-packages/esphome/components/` (`E/` below), aioesphomeapi 46.25.1. Web pages were read through a summarising fetch tool and the home-assistant/core and music-assistant/server `dev` branches, not pinned releases; anything not confirmed is marked UNVERIFIED.

## Short answer

Yes, and it is no longer experimental. ESPHome 2026.11.1 ships both a `speaker` media_player (Home Assistant sends a URL) and a Sendspin player (Music Assistant streams straight to the Panel). Home Assistant will show state and volume for the Panel's player, but **never title, artist or art**: the ESPHome API cannot carry them.

## 1. ESPHome speaker media_player

- Components: `i2s_audio` bus, `speaker` (platform `i2s_audio`, `dac_type: external`), `audio_dac: es8311`, `mixer` + `resampler` speakers, `media_player: platform: speaker` (`E/speaker/media_player/__init__.py:127-156`). It needs the network and `esp-idf` ESP32 only; `announcement_pipeline` is required, `media_pipeline` optional (lines 130-131). Pipelines may not share one speaker, so a `mixer` is needed for both (lines 81-91; esphome.io/components/media_player/speaker/).
- Minimal YAML (adapted from the esphome.io example; UNVERIFIED on this board, not compiled):

```yaml
i2s_audio: {i2s_lrclk_pin: GPIO45, i2s_bclk_pin: GPIO9, i2s_mclk_pin: GPIO42}
audio_dac: [{platform: es8311, id: dac, sample_rate: 48000}]   # 0x18; use_mclk default true
speaker:
  - {platform: i2s_audio, id: spk, dac_type: external, i2s_dout_pin: GPIO8, sample_rate: 48000, audio_dac: dac}
  - platform: mixer
    id: mix
    output_speaker: spk
    source_speakers: [{id: ann_in}, {id: media_in}]
  - {platform: resampler, id: ann_rs, output_speaker: ann_in}
  - {platform: resampler, id: media_rs, output_speaker: media_in}
media_player:
  - platform: speaker
    name: Panel speaker
    announcement_pipeline: {speaker: ann_rs, num_channels: 1}
    media_pipeline: {speaker: media_rs, num_channels: 2}
    buffer_size: 200000
```
  The amp enable (PA_CTRL GPIO46, active high) is not part of any of these components (no such option in `E/speaker/__init__.py`, `E/i2s_audio/speaker/__init__.py:160-185`, `E/es8311/audio_dac.py:36-47`): wire a `switch: gpio` driven from speaker/media_player automations. UNVERIFIED how best to time it (pop noise).
- Formats: FLAC (default), MP3, OPUS (48 kHz only), WAV (`E/media_player/__init__.py:103-111`; `E/audio/__init__.py:79-95`). Each pipeline advertises one format/rate/channels to Home Assistant, which transcodes with ffmpeg and proxies the URL (HA `esphome/media_player.py`, `_get_proxy_url`; esphome.io). `format: NONE` compiles all codecs (bigger flash). Speaker defaults 16 kHz mono 16-bit (`E/i2s_audio/speaker/__init__.py:160-168`); ES8311 coefficients exist for the vendor's MCLK 256x (`E/es8311/es8311.cpp:110-136`), UNVERIFIED for 44.1/48 kHz on this board.
- Plays a URL: `play_media` -> `start_url` (`E/speaker/media_player/speaker_media_player.cpp:552-555,172,192`), HTTP via `esp_http_client`. HTTPS is not documented on the page; `audio_http` has `ca_certificate_path` (`E/audio_http/media_source.py:51-71`). With HA proxying, the Panel fetches plain HTTP from HA, so HTTPS is moot for that path.
- Announce vs media: HA `announce: true` -> announcement pipeline; reported state is `PLAYING` while announcing (`E/api/api_connection.cpp:1113-1115`). Volume/mute: persisted, `volume_initial` 0.5, separate `announcement_volume` (esphome.io).
- Memory: `buffer_size` default **1,000,000 bytes per pipeline**, range 4000-4000000 (`__init__.py:132-134`; `audio_pipeline.cpp:329`); OPUS "very demanding", crashes likely if too many components (esphome.io). Panel has 8 MB PSRAM but only ~147 KB free internal heap at boot (docs/hardware.md), already used by LVGL, `online_image` and TLS. No flash or RAM figures available: UNVERIFIED, needs a compile and a heap log. Also `network.require_high_performance_networking()` is forced on (`__init__.py:116-124`).

## 2. What Home Assistant gets

- Native API state is only `state`, `volume`, `muted` (`aioesphomeapi/model.py:1382-1389`; `api_connection.cpp:1110-1119`). Features are static flags: play_media, browse, stop, volume set/mute, announce, plus pause/play (only with two pipelines, `speaker_media_player.cpp:589-596`) and turn on/off if configured (`media_player.h:83-87`). States: idle, playing, paused, off, on.
- HA's entity sets no `media_title`, `media_artist`, `entity_picture` or position (core `esphome/media_player.py`: none set; base-class defaults not read, UNVERIFIED). ESPHome has no field for them, so **nobody** populates them for the Panel's own player, not the Panel, not Music Assistant.

## 3. Music Assistant

- Two routes. (a) "Home Assistant Media Players" provider (needs the MA HA plugin): lists any HA `media_player` supporting `play_media`; for ESPHome devices it reads the advertised formats from diagnostics, uses that codec (e.g. FLAC 48k/16), flow mode, and calls `media_player.play_media` with a URL plus `bypass_proxy` (music-assistant.io/player-support/home-assistant/; server `hass_players/provider.py:171-180`, `player.py:274-297`). It also sends title/artist/image in `extra.metadata`, but its own comment says only Google Cast and DLNA use them, so ESPHome drops them (`player.py:288-290`).
- (b) **Sendspin** (native MA provider, on by default, "technical preview"): MA 2.11.0b4+ / Sendspin 1.0.0-rc1, mDNS and TCP 8928 reachable, one server at a time, synchronised multi-room (music-assistant.io/player-support/sendspin/; esphome.io/components/sendspin/). ESPHome side: `sendspin:` hub + `media_source: platform: sendspin` (16-96 kHz, flac/opus/pcm, 1 MB buffer) + `media_player: platform: speaker_source` (`E/sendspin/media_source/__init__.py:89-119`, `E/speaker_source/media_player.py`). Hub forces Wi-Fi power-save runtime control and esp-idf only (`E/sendspin/__init__.py:313-336`). Experimental.
- Sendspin pushes metadata to the *device*, not to HA: ESPHome `sendspin` text sensors (title/artist/album/album_artist), sensors (progress/duration) and an `image` (album/artist artwork, up to 4 slots) (`E/sendspin/text_sensor/__init__.py:30-33`; `E/sendspin/__init__.py:50-130`). Those would be Panel-side entities, usable by LVGL.
- "Cast" realistically = HA `play_media` with URL (works), or MA Sendspin (best). Chromecast/AirPlay emulation: none. ESPHome is not listed as its own MA provider.

## 4. Voice assistant, wake word, chime on the same hardware

- Mic and speaker on one I2S bus works only with `i2s_audio: full_duplex: true`: exactly one i2s mic, same rate, bits, mode, APLL and MCLK multiple on both; speakers must match the configured rate/channels; a resampler converts (`E/i2s_audio/__init__.py:286-326`; esphome.io/components/i2s_audio/). Without it they cannot run together.
- ES7210 is I2C-configured (`E/es7210/audio_adc.py`) and its channel mapping is already UNVERIFIED (docs/hardware.md); `micro_wake_word`/`voice_assistant` need 16 kHz mono (docs/hardware.md), so a 16 kHz bus with a 48 kHz music source means resampling everything to 16 kHz (poor music) unless 48 kHz stereo mic-side is read and downmixed: UNVERIFIED, needs a bench test. Sample-rate choice is the main conflict between music quality and voice.
- Ducking and announcements: `mixer_speaker.apply_ducking` (`E/mixer/speaker/__init__.py:139-160`) and the announcement pipeline give chime/TTS over music; `voice_assistant` takes a `media_player` (`E/voice_assistant/__init__.py:90,201`). One mixer output speaker serves all. Timer chime = a `media_player.speaker.play_on_device_media_file` announcement (`E/speaker/media_player/__init__.py:241-266`).

## 5. Known board problems

None found in a primary source for the 2.16 board (a search found only other Waveshare boards and a community post about one-consumer-at-a-time I2S on a different ePaper board: not authoritative). Open: PA_CTRL timing, ES7210 channel map, AXP2101 rails (docs/hardware.md). Wi-Fi light power-save (ADR 0003) may hurt streaming; Sendspin forces runtime control anyway.

## 6. Existing Detail view

The integration builds the note from `media_title`/`media_artist` and the art URL from `entity_picture` (`custom_components/esp_touch_panel/panel.py:182-190`; ADR 0005). For the Panel's own player those attributes are empty, so the Detail view shows state, volume ring, and Pause/Play controls but a blank note and the note-symbol fallback for art. For Sendspin playback only, the firmware could read its own sendspin title/artist text sensors and `image` directly (no HA, no download), and for HA `play_media` casts nothing is available. Alternative: for MA-initiated play, the integration could look up the MA queue's current item (UNVERIFIED how MA exposes it for a given player entity).

## Implications for scoping

Risks: internal RAM (147 KB free) vs audio tasks, TLS, LVGL; 1 MB buffers; Sendspin is preview/experimental; I2S sample-rate conflict with voice; speaker pop/PA timing; Wi-Fi power-save.
Questions for the owner: Is MA Sendspin (MA 2.11+) acceptable, or must plain HA `play_media` work? Is music quality (44.1/48k stereo, one small speaker) important, given voice wants 16 kHz? Is a blank title/art on HA's own card for this player acceptable?
Suggested work items: (A) audio bring-up: i2s_audio + es8311 + amp switch, play a local chime (also unlocks timer chime). (B) speaker media_player via HA URL, FLAC 48k via mixer/resampler, measure heap. (C) Sendspin media_source + speaker_source, MA discovery. (D) Detail view for the Panel's own player: Sendspin text sensors + image on Panel. (E) full_duplex with mic (feeds voice, the wake word and timers), decided before B fixes the bus rate.
