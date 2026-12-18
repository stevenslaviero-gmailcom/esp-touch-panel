# 36: Dashboard management in the Touch Panel Editor

**What to build:** The Editor adds, renames, sets the Room of, changes the Layout of, reorders (up and down buttons) and removes Dashboards (with a confirm step; the Home dashboard cannot be removed), each through websocket commands using the existing validation. A Layout change keeps the Tiles that still exist and drops the rest, as today. The options flow's Dashboard steps are removed.

**Blocked by:** 33

**Status:** done

- [x] Add, rename, Room, Layout, reorder and remove work in the Editor with Save and inline errors
- [x] Home dashboard cannot be removed; removal asks for confirmation
- [x] Layout change keeps Nickname, icon and colour of Tiles that remain
- [x] Options flow Dashboard steps removed; stored options shape unchanged
- [x] Tests through the websocket commands and the fake Panel
- [x] Integration MINOR bump, floor raised, `docs/versioning.md`
- [x] "Ticket 36 checklist" in `docs/testing.md`
- [x] Verified on the device

## Comments

- 2026-12-18: Verified on the device with integration 0.28.4 (firmware 0.26.5, unchanged). Along the way the Layout became a drop down of pictures and the Room box was renamed "Room (HA Area)" with the top choice "No auto-Room switching (Std Dashboard)".
