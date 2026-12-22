Status: ready-for-agent

# Close out v1: acceptance pass and documentation

Vocabulary follows `GLOSSARY.md` (see **Panel**, **Dashboard**, **Tile**, **Safe area**, **Status bar**, **Room**, **Pinned**, **Timer tile**, **List tile**, **Voice list**, **Touch Panel Editor**, **Screenshot**). No ADR is reopened. This spec covers the only work left across the tracker: ticket 17 in `.scratch/esp-touch-panel/issues/` ("Full acceptance pass and docs", still `ready-for-agent`) and the documentation drift that built up while tickets 01 to 38 were done one by one. Every other ticket is `done`, except 18 (`wontfix`).

## Problem Statement

Every feature of the Panel has been built and checked on its own, one ticket at a time, on a Panel that was often on a bench or on battery. I have never run everything together as one finished product, so I do not know that it is stable over an hour with Wi-Fi, Bluetooth, voice, wake word, music, timers, the list and the Touch Panel Editor all in use. The documents have also fallen behind: some still say the firmware "has not yet been compiled or run on the device", "not yet run on the device", or list things as "unverified" that were settled long ago. The spec's own list of unverified items (Wi-Fi power saving against battery, internal RAM with everything on, bottom-edge touch, the microphone channel, battery-chip rail setup, five pins read only from the wiki) has never been closed or explicitly moved out of v1. I cannot say "v1 is done" honestly until that is settled.

## Solution

One final pass that I run on the Panel from my personal computer, from a single combined checklist, and a documentation sweep that makes the documents match what is true. The pass ends with a 60-minute run of everything enabled that shows no restart and records the memory figures. Every item in the original spec's list of unverified items is either answered and written down, or explicitly moved out of v1 with a reason. At the end I say whether v1 is usable day to day, and that sign-off is recorded on ticket 17.

## User Stories

1. As the owner, I want one combined acceptance checklist, so that I run the finished Panel once instead of re-reading 38 ticket checklists.
2. As the owner, I want the checklist to say which firmware and integration versions to install, so that I test the build I mean to keep.
3. As the owner, I want the checklist to cover Safe area rendering at all four corners, so that nothing is clipped on the real display.
4. As the owner, I want it to cover touch on the very bottom edge (bottom-left, centre and right), so that the old doubt about touch below about y=381 is closed.
5. As the owner, I want it to cover the battery indicator while charging and discharging, so that the percentage, bolt and red-below-15% are seen together on the finished build.
6. As the owner, I want it to cover Home Assistant stopped and restarted and a Panel reboot, so that offline look, reconnect and recovery are checked with all features on.
7. As the owner, I want it to cover Dashboard switching by Room (walking between the two proxy Rooms), Pinned and the fallback to the Home dashboard, so that Room detection is checked with Bluetooth running beside everything else.
8. As the owner, I want it to cover a voice request by tap, by key and by wake word, so that all three ways to start voice work on the final build.
9. As the owner, I want it to confirm the wake word listens only while charging and is grey mic-off on battery, so that battery life is protected.
10. As the owner, I want it to cover a timer set by voice, its countdown on the Timer tile, the chime and alert, and cancelling it, so that the Timer tile is checked end to end.
11. As the owner, I want it to cover the List tile (tick an item, say "put milk on the list"), so that the shopping list works in the finished product.
12. As the owner, I want it to cover screen dim, sleep, wake by touch, key and pickup, and Quick settings, so that screen power is checked with everything running.
13. As the owner, I want it to cover music on the Panel (Sendspin) with voice ducking, so that audio is checked alongside voice.
14. As the owner, I want it to cover the Screenshot while voice is used, so that the earlier crash does not return.
15. As the owner, I want it to cover a Tile's Nickname, icon and colour showing correctly on the Panel after a change made in the Touch Panel Editor, so that the Editor is checked against the real screen.
16. As the owner, I want it to cover adding, reordering and removing a Dashboard in the Touch Panel Editor and the Panel following without a reflash, so that Dashboard management is checked on the device.
17. As the owner, I want the Weather entity, Room source and Voice list saved in the Touch Panel Editor to take effect, so that the settings for the whole home are checked.
18. As the owner, I want a 60-minute run with everything enabled and in use, so that a slow leak or periodic crash shows up.
19. As the owner, I want the run to log the internal heap every five minutes, its lowest value and PSRAM free, so that the memory headroom is a number I can read and compare with earlier figures.
20. As the owner, I want the run to show no restart, no `CRASH DETECTED ON PREVIOUS BOOT` and no error lines, so that "stable" means something checkable.
21. As the owner, I want the run's log returned as text only, so that nothing has to touch my development machine.
22. As the owner, I want every item in the original spec's unverified list to be marked answered or moved out of v1, so that nothing is left hanging.
23. As the owner, I want the Wi-Fi power-saving against battery question answered with a measured battery drain or a clear decision to leave it, so that I know the standby cost.
24. As the owner, I want the pins read only from the wiki (41, 17, 21, 13, 18) marked as proved by use or left flagged, so that the hardware notes are honest.
25. As the owner, I want `docs/hardware.md` to drop "not yet run on the device" and "unverified" lines that were settled (wake word, microphone channel, bottom-edge touch, RAM with Bluetooth), so that it reflects the real state.
26. As the owner, I want `docs/hardware.md` to record the final 60-minute memory figures, so that the next change has a baseline.
27. As the owner, I want `docs/flashing.md` to describe the current firmware (components to copy, secrets including `esp_touch_panel__encryption_key`, first-boot checks that match today's screen), so that I can reflash from scratch without knowing the history.
28. As the owner, I want `docs/testing.md` to gain the combined acceptance section and to keep the per-ticket checklists as history, so that nothing already verified is lost.
29. As the owner, I want a short entry point in the docs that lists the other documents (flashing, hardware, rooms, timers, voice list, tile options, testing, versioning), so that a new reader finds them.
30. As the owner, I want a failure found in the pass to be fixed as its own versioned change with a checklist entry, or recorded as a known issue moved out of v1, so that the pass never ends with a silent defect.
31. As the owner, I want ticket 17 set to `done` only after I confirm v1 is usable day to day, so that the sign-off is mine.
32. As the owner, I want ticket 17's boxes ticked with the date, versions and memory figures in its comments, so that the tracker shows what was run.
33. As a future maintainer, I want the final versions of both parts recorded in `docs/versioning.md` as the v1 release, so that I know which pair was accepted.
34. As a future maintainer, I want the automated test suite and firmware unit tests to pass at the accepted versions, so that the baseline is green.
35. As a future maintainer, I want known gaps listed in one place (for example accented letters in Tile text, Pinned not saved across a Home Assistant restart, timers not surviving a restart), so that they are decisions, not surprises.

## Implementation Decisions

- **Shape of the work.** Mostly verification and documents, with code changes only for defects the pass finds. No new feature is added by this spec.
- **One combined acceptance section** is added to the testing document, in the same style as the per-ticket checklists (tick boxes, "say what you saw"). It names the firmware and integration versions to install, and is organised by the areas listed in ticket 17: Safe area, touch including the bottom edge, battery, offline and reconnect, Room switching and Pinned, voice (tap, key, wake word), wake word only while charging, timers, the list, screen power, music, Screenshot, and the Touch Panel Editor. Per-ticket sections stay as they are.
- **The 60-minute run** uses USB power, Wi-Fi logging, the Bluetooth proxies on, the wake word on, music and voice used a few times, a timer running, and an Editor change made mid-run. The firmware's existing five-minute `heap:` report lines are the evidence; nothing new is added to the firmware for this.
- **Pass criteria** for the run: no restart, no crash marker, no error lines, and the internal heap shows no downward trend across the reports. The lowest internal free value is recorded in the hardware notes beside the earlier figures (ticket 12: 87 to 99 KB at report time, lowest ever 39.8 KB; ticket 13: about 54.5 KB lowest while a reply plays).
- **Original unverified list.** Each of the spec's items gets a one-line outcome in the hardware notes: Wi-Fi power saving versus battery; internal RAM of large pushes; bottom-edge touch; Bluetooth, LVGL, voice and wake word together in RAM (answered by ticket 12 and the run); microphone channel (settled: `left`); battery chip rail setup (settled: not needed); the five wiki-only pins (proved by use, or left flagged). Anything not settled is moved out of v1 by name in ticket 17's comments.
- **Documentation sweep.** Update the hardware notes (remove settled "unverified" and "not yet run" wording; add the final memory figures), the flashing guide (current firmware, components, secrets, first-boot checks) and the versioning doc (record the accepted pair as v1). Add a one-screen index of the documents. Wording stays consistent with the glossary.
- **Defects found.** Fixed as ordinary versioned changes under the repository rules (bump the changed part, raise the floor in the versions test, add a checklist section to the testing doc in the same commit). A defect I choose not to fix is listed under known gaps and moved out of v1.
- **Known gaps list** (one place, in the testing or hardware doc): accented letters in Tile text show as `?`; Pinned is not saved across a Home Assistant restart; timers do not survive a Panel reboot or a Home Assistant restart; the 5 s Room switch can be hidden or fooled by Bermuda's area flapping. Each is recorded as accepted for v1.
- **Sign-off.** Ticket 17 changes to `done` only after the owner says v1 is usable day to day, with the date, firmware and integration versions, and run figures appended to its comments.
- **No version bump for documents alone**, as in the earlier docs-only tickets (for example ticket 38); any code change bumps its part.

## Testing Decisions

- **What makes a good test here:** it checks what the owner can see or measure from outside: the screen, the Panel's behaviour, Home Assistant state, and the log. It does not inspect firmware or integration internals.
- **One seam:** the Panel on the bench, driven by the owner from the combined checklist and observed through the screen and a returned Wi-Fi log. For any defect that is found, a regression test is added at the seam that already exists for that area: the integration's fake Panel for push and option behaviour (`tests/`), or the firmware unit tests (`tests/firmware`) for pure logic such as the battery curve and voice stages.
- **Automated suites as a gate:** the integration tests, the versions test and the firmware unit tests run and pass at the accepted versions before sign-off.
- **Prior art:** the per-ticket checklists in `docs/testing.md` (especially 12 for the Room switching and memory run, 13 for voice, 14 for the wake word, 15 for timers, 33 to 37 for the Editor) are the source of the combined checklist's steps; the Wi-Fi log and `heap:` report approach from tickets 12 and 13 is reused.
- **Not automated:** the 60-minute run and the visual and touch checks stay manual; there is no frontend or device test tooling in the repository and none is added.

## Out of Scope

- Any new feature, Tile type, Layout or Editor capability.
- Accented letters in the Tile font (recorded as a known gap).
- Saving Pinned or timers across restarts (recorded as accepted).
- Ticket 18 (battery dim cue), which is `wontfix`.
- Changing the push protocol, the Room detection method (ADR 0002) or the Voice list design (ADR 0007).
- Automated end-to-end tests on the device, or a JavaScript test setup (ADR 0008).
- A public release, packaging for other people, or HACS publishing.

## Further Notes

- This spec reduces to one ticket's worth of work plus its documentation sweep; it is written as a spec so the combined checklist, the outcome of each unverified item, and the known-gaps list are decided in one place. It can be split into a verification ticket and a docs ticket when it is planned.
- Ticket 17's own acceptance boxes remain the source of truth for done; this spec only adds the detail behind them.
- The Touch Panel Editor spec (`.scratch/touch-panel-editor/spec.md`) is fully delivered by tickets 33 to 37 (all `done`); it states integration 0.23.0 as "current", which is out of date (current: integration 0.28.4, firmware 0.26.5) and can be left or corrected during the sweep.
- Origin: invoked as `/to-spec` for "any remaining items left to complete" on 2026-12-18, after a scan of every ticket's `Status:` line.
