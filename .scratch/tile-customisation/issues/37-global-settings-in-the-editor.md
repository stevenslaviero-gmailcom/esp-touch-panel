# 37: Global settings in the Touch Panel Editor

**What to build:** Weather, Room source and Voice list move into a Settings section of the Editor, as websocket commands over the existing logic (`voice_list.py` and its alias refusal rules from ADR 0007 are reused unchanged), with Home Assistant's `ha-entity-picker` for entities. "Configure" is left showing only a line that points to the Touch Panel Editor.

**Blocked by:** 33

**Status:** done

- [x] Weather, Room source and Voice list editable in the Editor with Save and inline errors, including the Voice list clash refusals
- [x] Options flow editing steps removed; "Configure" only points to the Editor
- [x] Tests through the websocket commands (including the Voice list refusals)
- [x] Integration MINOR bump, floor raised, `docs/versioning.md`
- [x] "Ticket 37 checklist" in `docs/testing.md`
- [x] Verified on the device

## Comments

- 2026-12-18: Verified on the device with integration 0.28.4 (firmware 0.26.5, unchanged). Weather, Room source and Voice list are behind a blue "Settings" pill (cog) at the top right of the Editor; Configure only points to the Editor.
