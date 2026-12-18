# 35: Icon grid in the Touch Panel Editor

**What to build:** The same pattern as ticket 34 for the Tile icon: a swatch showing the current icon opens a grid of the curated icons, drawn with Home Assistant's `ha-icon` from the `mdi:` names sent from `icons.py`. Hover shows each icon's exact name, the selected icon's name is shown, the grid is keyboard operable, and "Clear" returns the Tile to its default icon (the entity's own icon if in the set, else the kind default). Only icons the Panel can draw are offered.

**Blocked by:** 33

**Status:** done

- [x] Grid of the curated icons, names sent from Python; no copy in JavaScript
- [x] Hover text and accessible label give each icon's name; selected icon's name shown; keyboard operable
- [x] Clear removes the icon (key absent in stored options); default resolution unchanged
- [x] Tests through the websocket commands (set, change, clear, icon outside the set refused)
- [x] Integration MINOR bump, floor raised, `docs/versioning.md`; `docs/tile-options.md` updated
- [x] "Ticket 35 checklist" in `docs/testing.md`
- [x] Verified on the device

## Comments

- 2026-12-18: Verified on the device with integration 0.26.1 (firmware 0.26.5, unchanged). 0.26.1 lets the arrow keys reach Clear in both the colour and icon grids. As for the colour, the selected icon's name is the swatch's hover text and accessible label, not written beside it.
