# 42: Known gaps and v1 sign-off

**What to build:** At sign-off, strip ticket references from the public-facing documents (see the box below). The known gaps are listed in one place as accepted decisions: accented letters in Tile text show as `?`, Pinned is not saved across a Home Assistant restart, timers do not survive a Panel reboot or a Home Assistant restart, the 5 s Room switch can be fooled by Bermuda's area flapping, plus anything moved out of v1 by ticket 41. The accepted firmware and integration pair is recorded in the versioning document as the v1 release. The owner confirms v1 is usable day to day; only then are this ticket and ticket 17 set to done, with the date, the versions and the run figures in their comments.

**Blocked by:** 41 (Run the acceptance pass and close defects)

**Status:** done

- [x] One known-gaps list exists, each entry marked accepted for v1 with its reason
- [x] The versioning document records the accepted firmware and integration versions as v1
- [x] Every mention of a ticket ("ticket 13", "ticket 05", "tickets 13 to 15" and the like) is removed from the documents in `docs/` and the `docs/README.md` index, rewritten to say what happened instead (for example the firmware version and date), because the repository will be shared openly. `docs/testing.md` is organised by ticket: rename its sections by feature and drop the numbers. Check with `grep -ni ticket docs/*.md` (also `firmware/` and `custom_components/` comments and `docs/adr/`, which cite tickets too)
- [x] The owner confirms v1 is usable day to day
- [x] Ticket 17 is set to done with the date, versions and run figures in its comments

## Comments

- From ticket 41 (2026-12-21), to list as accepted known gaps: (1) a live Screenshot view or the editor polling every 2 s stalls the main loop for 400 to 1000 ms, which can delay the speaker and reset the wake word buffer while music starts; (2) `Cannot receive audio, buffer is full` is logged on spoken replies though they play in full; (3) the `min_free_ever` field in `music:`, `chime:` and `set_layout` log lines includes PSRAM; (4) Wi-Fi power saving stays at `light`, battery drain between modes not measured. Run figures for ticket 17: lowest internal `min_free` 32,924 bytes, PSRAM free 6,018,224 bytes at the end, internal free about 86.6 KB flat.

- 2026-12-21: known gaps in `docs/known-gaps.md`; v1 pair (integration 0.28.5, firmware 0.26.6, proxy 0.1.1) recorded in `docs/versioning.md`; ticket mentions removed from `docs/`, `firmware/`, `custom_components/` and `tests/` (comment-only, hence the patch bumps). `docs/agents/` (issue tracker docs) and `.scratch/` keep the word on purpose. Waiting on: the owner confirming v1 is usable day to day, then setting this and ticket 17 to done.
- 2026-12-21: the owner confirmed v1 is usable day to day. Done; ticket 17 set to done too.
