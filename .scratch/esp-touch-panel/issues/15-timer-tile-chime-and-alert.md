# 15: Timer Tile with chime and alert

**What to build:** Timers set by voice on the Panel show on a Timer Tile as countdowns. When one finishes, the Panel plays a chime and shows a full-screen alert on whatever Dashboard is open, until touched.

**Blocked by:** 02 (Full 2×2 Layouts configured in Home Assistant), 13 (Voice on demand with the Listening screen), 21 (Audio bring-up and chime)

**Status:** ready-for-agent

- [ ] Saying a timer request creates a timer that appears on the Timer Tile with a live countdown
- [ ] Several timers show and count down correctly, and cancelling one removes it
- [ ] A finished timer plays a chime and shows a full-screen alert on any Dashboard until touched
- [ ] The Timer Tile can be placed on any Dashboard, including the Home dashboard
- [x] Integration tests (fake Panel) cover timer data pushed, if the integration is involved
- [ ] Verified on the device
