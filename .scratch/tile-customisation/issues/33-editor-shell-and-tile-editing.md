# 33: Touch Panel Editor: shell and Tile editing

**What to build:** A Touch Panel Editor sidebar entry (admin only, titled "Touch Panel Editor"), a plain single-file JavaScript custom element served by the integration (no build step), and websocket commands that list the Dashboards with their Tiles and return the choices the form needs. The Editor lets the owner edit a Dashboard's Tiles (entity per Tile, Nickname, Timer tile) with an explicit Save for the Dashboard, an unsaved-changes cue, and validation errors from Python shown against the field. Saving writes the same stored options as today and applies to the Panel only on success. Colour and icon stay as the options flow's dropdowns until tickets 34 and 35. The options flow's Tiles step is removed. Follow ADR 0008; vocabulary per `GLOSSARY.md` (Touch Panel Editor, never "custom panel").

**Blocked by:** 32: Tile icon end to end

**Status:** done

- [x] Sidebar entry for admins only; opens the Editor
- [x] Websocket commands read and write Dashboards and Tiles, validated by the existing `layout.validate*` rules; the Nickname limit is sent from Python
- [x] Tiles of a Dashboard editable with Save; errors shown inline; nothing reaches the Panel until a successful save
- [x] Options flow Tiles step removed; stored options shape unchanged, existing Dashboards load as they were
- [x] Tests go through the websocket commands and the fake Panel; the options-flow Tile tests are rewritten, one behaviour per test
- [x] Integration MINOR bump, floor raised in `tests/test_versions.py`, noted in `docs/versioning.md`; firmware untouched
- [x] "Ticket 33 checklist" in `docs/testing.md` (integration version to install; open the Editor in the browser and on a phone)
- [x] Verified on the device

## Comments

- 2026-12-16: Verified on the device with integration 0.24.2 (firmware 0.26.5, unchanged). Two fixes came out of the checks: 0.24.1 (the page ignores entity-picker events that are not edits) and 0.24.2 (a save is answered once the options are stored, not after the Panel push, which left "Unsaved changes" showing).
