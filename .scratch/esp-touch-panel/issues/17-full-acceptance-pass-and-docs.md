# 17: Full acceptance pass and docs

**What to build:** The complete on-device acceptance checklist is run from the owner's personal computer against the finished v1, and the documentation is brought up to date. This is the integrate-and-verify ticket: it closes the unverified items in the spec's further notes.

**Blocked by:** 04 (Offline state and reconnect), 09 (Media player Detail view with album art), 10 (Weather Tile and forecast Detail view), 14 (Wake word while charging), 15 (Timer Tile with chime and alert), 16 (List Tile and shopping list)

**Status:** done

- [x] The acceptance checklist covers Safe area rendering, touch including the bottom edge, battery, offline and reconnect, Dashboard switching by Room, voice, wake word only while charging, timers, the list, and screen power
- [x] A 60-minute run with everything enabled shows no restarts, with memory recorded
- [x] Every item in the spec's further notes is either resolved and recorded, or explicitly moved out of v1
- [x] The flashing and testing documents match what was actually done, and the hardware notes are current
- [x] The owner confirms v1 is usable day to day

## Comments

- 2026-12-18: Detail planned in `.scratch/v1-acceptance/` as tickets 39 to 42 (docs sweep, combined checklist, the run, sign-off). This ticket is set to done by ticket 42.
- 2026-12-21: done. v1 accepted on the pair integration 0.28.5, firmware 0.26.6, proxy firmware 0.1.1 (acceptance pass run on 0.28.4 / 0.26.5 / 0.1.0; the step to the v1 versions changed only comments). 60-minute run: no restart, lowest internal `min_free` 32,924 bytes, PSRAM free 6,018,224 bytes at the end, internal free about 86.6 KB flat. Known gaps are in `docs/known-gaps.md`. The owner confirmed v1 is usable day to day.
