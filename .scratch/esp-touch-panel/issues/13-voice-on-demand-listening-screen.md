# 13: Voice on demand with the Listening screen

**What to build:** Tapping the screen or pressing the key starts voice. The request is handled by the local Assist pipeline (Whisper, Piper, built-in intents). The whole screen becomes a Listening screen icon that moves through listening, thinking and speaking, shows an error icon if Home Assistant does not respond, and returns to the Dashboard about 2 seconds after the reply ends; a tap cancels it. The Status bar gets a mic icon (mic-off when the wake word is not active), and Quick settings gain mic mute.

**Blocked by:** 11 (Screen power and Quick settings), 21 (Audio bring-up and chime)

**Status:** ready-for-agent

- [ ] A spoken request such as turning a light on works end to end and is answered by voice
- [ ] The Listening screen shows the listening, thinking, speaking and error stages
- [ ] The screen returns to the Dashboard about 2 seconds after the reply, and a tap cancels
- [ ] Mic mute in Quick settings stops voice capture and shows the mic-off icon
- [ ] The microphone-to-channel mapping on the audio chip is determined and recorded
- [ ] Memory headroom with the screen, Wi-Fi and voice running is measured and recorded
- [ ] Verified on the device and a log is returned

## Comments

Implemented in firmware 0.18.0 (2026-12-07), not yet run on the device: the Listening screen stages and mic mute logic are unit tested (`tests/firmware/test_voice.cpp`), the YAML passes `esphome config`. Checklist in `docs/testing.md` (Ticket 13). Choices made: a tap on the Status bar, a gap between Tiles or the bottom strip starts voice (a Tile tap still presses the Tile); the key starts voice on an awake Panel and only wakes a sleeping one; the error icon shows 3 s; a request with no answer from Home Assistant for 30 s becomes the error; the Status bar mic is a plain white mic, and a red mic-off only when muted (owner decision 2026-12-08, replacing the spec's mic-off when the wake word is not active); the Listening screen is not in the Screenshot. The microphone channel (`mic_channel`) and heap figures are still to be recorded from the device.
