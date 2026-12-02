# 11: Screen power and Quick settings

**What to build:** The screen dims after 30 seconds without touch and sleeps after 2 minutes, waking on a touch or key press. A swipe down from the top edge opens Quick settings with a brightness slider and a sleep button. Waking when the Panel is picked up is included if the motion sensor is usable; if it is not, record why.

**Blocked by:** 03 (Status bar inside the Safe area)

**Status:** ready-for-agent

- [ ] Dim and sleep happen at the stated times and wake on touch and on the key
- [ ] Quick settings open from a top-edge swipe, and brightness and sleep work
- [ ] The top-edge swipe does not conflict with Status bar content or Tile taps
- [ ] Pickup wake works, or the reason it does not is recorded in the hardware notes
- [ ] Verified on the device, including that the battery draw is noticeably lower while asleep

- [ ] Screenshot while asleep (ticket 20): with the Panel asleep, the download button on the Screenshot entity gives a picture of the awake view, and the Panel returns to its previous sleep state afterwards. Ticket 20 has no sleep handling yet; add it here and tick it off in the ticket 20 checklist in `docs/testing.md`.

## Comments

- 2026-11-27: The 30 second dim also serves as the owner's visible cue that the Panel is saving power (the Wi-Fi power-save setting, ADR 0003, shows nothing on screen). A separate 60 second battery-only dim was considered and dropped (ticket 18).
