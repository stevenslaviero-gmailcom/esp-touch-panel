# 22: The Panel as a media player Music Assistant can stream to

**What to build:** The Panel is itself a media player: from Music Assistant (and Home Assistant) the owner picks the Panel and streams music that plays from its local speaker, with no other device. Use ESPHome's Sendspin route (`sendspin` with `media_source` and `speaker_source`), which Music Assistant 2.11.0b4 or newer streams to directly. See `docs/research/panel-as-media-player.md` and ADR 0006.

**Blocked by:** 21 (Audio bring-up)

**Status:** ready-for-agent

**Decisions already made (2026-12-04):** Sendspin, not plain `play_media`. Quality is not important. A bare title and artwork on Home Assistant's own card for this player is acceptable (ESPHome's protocol carries only state, volume and mute); the Panel's screen shows them (ticket 23). Sendspin is experimental in ESPHome 2026.11.1: say so in the ticket's result if it misbehaves.

- [ ] Home Assistant shows a media player entity for the Panel, with state and volume
- [ ] Music Assistant lists the Panel as a player; starting a track there plays it from the Panel's speaker
- [ ] Pause, resume, skip and volume from Music Assistant or Home Assistant take effect on the Panel
- [ ] Playing music does not stall the display or touch, and heap stays above a safe margin (record the numbers)
- [ ] A voice or chime sound (ticket 21's) can still play, and what happens to music while it plays is recorded
- [ ] Verified on the device (Music Assistant version recorded)
