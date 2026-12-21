# 41: Run the acceptance pass and close defects

**What to build:** The owner runs the combined checklist and the 60-minute run on the Panel and returns the log as text. The results are recorded: the heap figures go in the hardware notes beside the earlier ones, and each item in the original spec's list of unverified items is closed with its answer or moved out of v1 by name. A defect found is fixed as its own versioned change (bump the part, raise the floor in the versions test, add a checklist section in the same commit), or, if the owner chooses not to fix it, listed for the known-gaps ticket. The Wi-Fi power saving against battery question is answered with a measured drain or a clear decision to leave it.

**Blocked by:** 39 (Documentation sweep for v1), 40 (Combined acceptance checklist)

**Status:** done

- [x] Every box in the combined checklist is ticked, or its failure is recorded with a fix or a decision
- [x] The 60-minute run shows no restart, no crash marker and no downward heap trend; the lowest internal free and PSRAM free are recorded in the hardware notes
- [x] Every item in the original spec's unverified list is answered and recorded, or explicitly moved out of v1
- [x] Each defect found has a regression test at the existing seam (fake Panel or firmware unit tests) and a version bump, or is passed to ticket 42 as a known gap
- [x] The integration tests, the versions test and the firmware unit tests pass at the accepted versions

## Comments

2026-12-21, owner run on the Panel. No code changed, so no version bump: the accepted pair stays as it is in `docs/versioning.md`.

- Combined checklist: every box ticked (bottom edge reached y=479).
- 60-minute run (log from 15:14 to 16:15): no restart, no crash marker, no downward heap trend. Internal free about 86.6 KB at the reports; lowest `min_free` 32,924 bytes; PSRAM free 6,018,224 bytes at the end, lowest `min_free` 5,193,200. Recorded in `docs/hardware.md` ("Acceptance run").
- Original unverified list: all answered in `docs/hardware.md`. Wi-Fi power saving against battery: decision to leave it at `light`, not measured.
- No defects found, so no fixes. Passed to ticket 42 as known gaps (accepted): Screenshot captures take 400 to 1000 ms with the Screenshot view or editor polling every 2 s, which stalls the main loop (music start then delayed the speaker 347 ms and reset the wake word ring buffer twice); `Cannot receive audio, buffer is full` logged on spoken replies although the reply is heard in full; the `min_free_ever` value in the `music:`, `chime:` and `set_layout` log lines is PSRAM-inclusive and easy to misread.
