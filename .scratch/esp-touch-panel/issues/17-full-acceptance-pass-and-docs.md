# 17: Full acceptance pass and docs

**What to build:** The complete on-device acceptance checklist is run from the owner's personal computer against the finished v1, and the documentation is brought up to date. This is the integrate-and-verify ticket: it closes the unverified items in the spec's further notes.

**Blocked by:** 04 (Offline state and reconnect), 09 (Media player Detail view with album art), 10 (Weather Tile and forecast Detail view), 14 (Wake word while charging), 15 (Timer Tile with chime and alert), 16 (List Tile and shopping list)

**Status:** ready-for-agent

- [ ] The acceptance checklist covers Safe area rendering, touch including the bottom edge, battery, offline and reconnect, Dashboard switching by Room, voice, wake word only while charging, timers, the list, and screen power
- [ ] A 60-minute run with everything enabled shows no restarts, with memory recorded
- [ ] Every item in the spec's further notes is either resolved and recorded, or explicitly moved out of v1
- [ ] The flashing and testing documents match what was actually done, and the hardware notes are current
- [ ] The owner confirms v1 is usable day to day

## Comments

- 2026-12-18: Detail planned in `.scratch/v1-acceptance/` as tickets 39 to 42 (docs sweep, combined checklist, the run, sign-off). This ticket is set to done by ticket 42.
