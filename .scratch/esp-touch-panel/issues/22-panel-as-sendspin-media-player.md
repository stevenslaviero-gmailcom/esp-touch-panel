# 22: The Panel as a media player Music Assistant can stream to

**What to build:** The Panel is itself a media player: from Music Assistant (and Home Assistant) the owner picks the Panel and streams music that plays from its local speaker, with no other device. Use ESPHome's Sendspin route (`sendspin` with `media_source` and `speaker_source`), which Music Assistant 2.11.0b4 or newer streams to directly. See `docs/research/panel-as-media-player.md` and ADR 0006.

**Blocked by:** 21 (Audio bring-up)

**Status:** done

**Decisions already made (2026-12-04):** Sendspin, not plain `play_media`. Quality is not important. A bare title and artwork on Home Assistant's own card for this player is acceptable (ESPHome's protocol carries only state, volume and mute); the Panel's screen shows them (ticket 23). Sendspin is experimental in ESPHome 2026.11.1: say so in the ticket's result if it misbehaves.

- [x] Home Assistant shows a media player entity for the Panel, with state and volume
- [x] Music Assistant lists the Panel as a player; starting a track there plays it from the Panel's speaker
- [x] Pause, resume, skip and volume from Music Assistant or Home Assistant take effect on the Panel
- [x] Playing music does not stall the display or touch, and heap stays above a safe margin (record the numbers)
- [x] A voice or chime sound (ticket 21's) can still play, and what happens to music while it plays is recorded
- [x] Verified on the device (Music Assistant version recorded)

## Result

Verified on the device with firmware 0.12.4 (integration 0.10.0 unchanged) and Music Assistant 2.10.15 (stable; Sendspin players already worked there, so the "2.11.0b4 or newer" in ADR 0006 and the research file is not needed).

- Heap: about 58 KB internal free while music plays, about 48 KB during a chime over music (see `docs/hardware.md`).
- Chime during music: the music is ducked 8 dB (mixer `apply_ducking`, only the music source) and fades back up.
- Volume: the slider is stretched over hardware 0.30 to 0.80 (`volume_min` / `volume_max`); below 0.30 is inaudible, above 0.80 breaks up.
- Found on the way: the mixer's per-source buffer defaults to 100 ms and truncates anything longer written in one go; set `buffer_duration` for such sources. `media_player.volume_set` lowers the shared output volume, chime included, so it is no good for ducking.
- Sendspin is experimental in ESPHome 2026.11.1; no misbehaviour beyond one slow first start of music early in testing.
