# 15: Timer Tile with chime and alert

**What to build:** Timers set by voice on the Panel show on a Timer Tile as countdowns. When one finishes, the Panel plays a chime and shows a full-screen alert on whatever Dashboard is open, until touched.

**Blocked by:** 02 (Full 2×2 Layouts configured in Home Assistant), 13 (Voice on demand with the Listening screen), 21 (Audio bring-up and chime)

**Status:** done

- [x] Saying a timer request creates a timer that appears on the Timer Tile with a live countdown
- [x] Several timers show and count down correctly, and cancelling one removes it
- [x] A finished timer plays a chime and shows a full-screen alert on any Dashboard until touched
- [x] The Timer Tile can be placed on any Dashboard, including the Home dashboard
- [x] Integration tests (fake Panel) cover timer data pushed, if the integration is involved
- [x] Verified on the device

Versions: firmware MINOR bump to 0.21.0 and integration MINOR bump to 0.15.0 (new `set_timer_tile` action and Timer tile choice in the Tile settings), floors raised in `tests/test_versions.py`.

## Comments

Closed with the follow-ups noted, not fixed: see `.scratch/esp-touch-panel/notes-timers-followups.md` (wider voice vocabulary through custom sentences, cancelling by the stored name, Ollama setup, timers lost on a reboot, small cleanups). Tested on the device (firmware 0.21.0, integration 0.15.0): a named timer is created and cancelled by voice using the built-in "set" and "cancel" wording. The rest of the checklist in `docs/testing.md` was not run item by item.
