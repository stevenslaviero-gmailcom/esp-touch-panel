# 11: Screen power and Quick settings

**What to build:** The screen dims after 30 seconds without touch and sleeps after 2 minutes, waking on a touch or key press. A swipe down from the top edge opens Quick settings with a brightness slider and a sleep button. Waking when the Panel is picked up is included if the motion sensor is usable; if it is not, record why.

**Blocked by:** 03 (Status bar inside the Safe area)

**Status:** done

- [x] Dim and sleep happen at the stated times and wake on touch and on the key
- [x] Quick settings open from a top-edge swipe, and brightness and sleep work
- [x] The top-edge swipe does not conflict with Status bar content or Tile taps
- [x] Pickup wake works, or the reason it does not is recorded in the hardware notes
- [x] Verified on the device, including that the battery draw is noticeably lower while asleep

- [x] Screenshot while asleep (ticket 20): with the Panel asleep, the download button on the Screenshot entity gives a picture of the awake view, and the Panel returns to its previous sleep state afterwards. Ticket 20 has no sleep handling yet; add it here and tick it off in the ticket 20 checklist in `docs/testing.md`.

## Comments

- 2026-11-27: The 30 second dim also serves as the owner's visible cue that the Panel is saving power (the Wi-Fi power-save setting, ADR 0003, shows nothing on screen). A separate 60 second battery-only dim was considered and dropped (ticket 18).

Implemented: firmware 0.17.3 (integration unchanged, 0.14.0). Dim and sleep come from `panel_power/power_logic.h` (unit tested); sleep turns the display brightness to 0 and LVGL keeps running, so the Screenshot works while asleep. Wake on touch (a shield swallows the waking touch), the user key, and pickup (QMI8658 `moving`, switch `Wake on pickup`). Quick settings from a swipe down that starts above the Tile grid. 0.17.1 and 0.17.2 fixed the saved brightness not surviving a reboot (confirmed on the device). Pickup wake worked but was too sensitive (woke on its own on a window sill); firmware 0.17.3 raised it to 0.2 g for 300 ms and the owner confirmed on the device that a heavy tap nearby no longer wakes it while a pickup does. Mic mute is left for the voice tickets.

Closed by the owner (2026-12-07): verified on the device. Battery: no noticeable difference between asleep and in use; the battery is small and the AMOLED share of the draw is too, so the saving is negligible in practice and accepted as it is.
