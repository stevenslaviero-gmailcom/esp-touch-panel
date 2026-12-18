# 35: Icon grid in the Touch Panel Editor

**What to build:** The same pattern as ticket 34 for the Tile icon: a swatch showing the current icon opens a grid of the curated icons, drawn with Home Assistant's `ha-icon` from the `mdi:` names sent from `icons.py`. Hover shows each icon's exact name, the selected icon's name is shown, the grid is keyboard operable, and "Clear" returns the Tile to its default icon (the entity's own icon if in the set, else the kind default). Only icons the Panel can draw are offered.

**Blocked by:** 33

**Status:** ready-for-agent

- [ ] Grid of the curated icons, names sent from Python; no copy in JavaScript
- [ ] Hover text and accessible label give each icon's name; selected icon's name shown; keyboard operable
- [ ] Clear removes the icon (key absent in stored options); default resolution unchanged
- [ ] Tests through the websocket commands (set, change, clear, icon outside the set refused)
- [ ] Integration MINOR bump, floor raised, `docs/versioning.md`; `docs/tile-options.md` updated
- [ ] "Ticket 35 checklist" in `docs/testing.md`
- [ ] Verified on the device
