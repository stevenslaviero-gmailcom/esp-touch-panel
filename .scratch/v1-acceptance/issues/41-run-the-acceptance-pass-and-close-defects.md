# 41: Run the acceptance pass and close defects

**What to build:** The owner runs the combined checklist and the 60-minute run on the Panel and returns the log as text. The results are recorded: the heap figures go in the hardware notes beside the earlier ones, and each item in the original spec's list of unverified items is closed with its answer or moved out of v1 by name. A defect found is fixed as its own versioned change (bump the part, raise the floor in the versions test, add a checklist section in the same commit), or, if the owner chooses not to fix it, listed for the known-gaps ticket. The Wi-Fi power saving against battery question is answered with a measured drain or a clear decision to leave it.

**Blocked by:** 39 (Documentation sweep for v1), 40 (Combined acceptance checklist)

**Status:** ready-for-agent

- [ ] Every box in the combined checklist is ticked, or its failure is recorded with a fix or a decision
- [ ] The 60-minute run shows no restart, no crash marker and no downward heap trend; the lowest internal free and PSRAM free are recorded in the hardware notes
- [ ] Every item in the original spec's unverified list is answered and recorded, or explicitly moved out of v1
- [ ] Each defect found has a regression test at the existing seam (fake Panel or firmware unit tests) and a version bump, or is passed to ticket 42 as a known gap
- [ ] The integration tests, the versions test and the firmware unit tests pass at the accepted versions

## Comments
