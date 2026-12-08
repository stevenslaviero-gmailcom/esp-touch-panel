# 13: Voice on demand with the Listening screen

**What to build:** Tapping the screen or pressing the key starts voice. The request is handled by the local Assist pipeline (Whisper, Piper, built-in intents). The whole screen becomes a Listening screen icon that moves through listening, thinking and speaking, shows an error icon if Home Assistant does not respond, and returns to the Dashboard about 2 seconds after the reply ends; a tap cancels it. The Status bar gets a mic icon (mic-off when the wake word is not active), and Quick settings gain mic mute.

**Blocked by:** 11 (Screen power and Quick settings), 21 (Audio bring-up and chime)

**Status:** done

- [x] A spoken request such as turning a light on works end to end and is answered by voice
- [x] The Listening screen shows the listening, thinking, speaking and error stages
- [x] The screen returns to the Dashboard about 2 seconds after the reply, and a tap cancels
- [x] Mic mute in Quick settings stops voice capture and shows the mic-off icon
- [x] The microphone-to-channel mapping on the audio chip is determined and recorded
- [x] Memory headroom with the screen, Wi-Fi and voice running is measured and recorded
- [x] Verified on the device and a log is returned

## Comments

Implemented in firmware 0.18.0 (2026-12-07), not yet run on the device: the Listening screen stages and mic mute logic are unit tested (`tests/firmware/test_voice.cpp`), the YAML passes `esphome config`. Checklist in `docs/testing.md` (Ticket 13). Choices made: a tap on the Status bar, a gap between Tiles or the bottom strip starts voice (a Tile tap still presses the Tile); the key starts voice on an awake Panel and only wakes a sleeping one; the error icon shows 3 s; a request with no answer from Home Assistant for 30 s becomes the error; the Status bar mic is a plain white mic, and a red mic-off only when muted (owner decision 2026-12-08, replacing the spec's mic-off when the wake word is not active); the Listening screen is not in the Screenshot. The microphone channel (`mic_channel`) and heap figures are still to be recorded from the device.

Verified on the device with firmware 0.18.3 (2026-12-08, owner report): all checklist items passed, including music, the error cases (Home Assistant unreachable, Whisper stopped), cancel, mic mute and the key. Microphone channel `left` and heap headroom (about 64 KB idle, 54.5 KB lowest while a reply plays, no leak) recorded in `docs/hardware.md`. Fixes found on the way: the start of the reply was dropped until the voice speaker was started early (0.18.1), the error icon waited 30 s when Home Assistant ignored the request (0.18.2, now 5 s), and the Status bar mic is plain unless muted (0.18.3). After this was marked done a crash was found: the Screenshot aborted with `std::bad_alloc` while voice ran (firmware 0.18.3, on battery, Screenshot entity open, many requests; details in `docs/hardware.md`). Fixed in 0.18.4 (the JPEG copy is kept in PSRAM, with no abort when allocation fails); one more checklist box in `docs/testing.md` is open until it is checked on the device. A short "ding" before replies to light commands comes from Home Assistant's pipeline (the same on another speaker), not the Panel.
