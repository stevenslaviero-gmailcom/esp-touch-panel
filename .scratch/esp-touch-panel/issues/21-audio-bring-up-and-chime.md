# 21: Audio bring-up: speaker, shared bus and a local chime

**What to build:** The firmware has no audio yet. Bring up the speaker path on the Waveshare board (ESPHome `i2s_audio`, the ES8311 `audio_dac`, the speaker amplifier enable on GPIO46) and play a short chime from the Panel, so every later audio ticket (this one's followers 22 and 23, plus voice and the timer chime, 13 to 15) starts from a working speaker. See `docs/research/panel-as-media-player.md`.

**Blocked by:** none

**Status:** ready-for-agent

**Decisions already made:** music quality is not important (answered 2026-12-04), so run the shared I2S bus at **one rate that suits voice (16 kHz)**, in `full_duplex` mode so the microphones (ES7210) and speaker can later run together; do not chase 44.1 or 48 kHz. Whether the ES7210 microphone channel mapping and `full_duplex` work on this board is unverified: this ticket settles the speaker half and records what it learns about the rest.

- [x] A speaker component is configured for the ES8311 at 16 kHz on the shared bus, with the amplifier enabled only while sound plays (no hiss or pop at rest)
- [x] The Panel can play a short chime on demand (a Home Assistant action or a log-triggered test), audible from the local speaker
- [ ] Free internal heap before and after is logged and recorded in `docs/hardware.md` (about 147 KB was free before audio)
- [x] Display, touch, Wi-Fi and the Screenshot still work with audio configured
- [x] `docs/hardware.md` records what was learned about `full_duplex` and the shared bus, for tickets 13 to 15
- [x] Verified on the device

## Comments

Verified on the device with firmware 0.11.2 (2026-12-04, owner report): chime plays, display, touch, Wi-Fi and the Screenshot work with audio configured. The 0.11.0 build failed on an id clash (`detail` vs ArduinoJson), fixed in 0.11.2. Still open: the free-heap figures in `docs/hardware.md` were not recorded; fill them from the `chime: free_internal=` log lines (or carry to ticket 22).
