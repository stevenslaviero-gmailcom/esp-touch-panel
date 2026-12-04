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
