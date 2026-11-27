# 02: Full 2×2 Layouts configured in Home Assistant

**What to build:** The owner picks a Layout preset for a Dashboard and an entity for each Tile in Home Assistant settings screens, and the Panel shows it: four 1×1 Tiles, two side by side, two stacked, one two-Cell Tile beside two 1×1 Tiles (both orientations), or one Tile filling all four Cells. No reflashing is needed to change it. Also settle two open risks from the prototype: the internal-memory cost of pushing a whole Layout in one message, and the Wi-Fi power-saving setting (the prototype saw 50 to 90 ms after idle gaps).

**Blocked by:** 01 (Walking skeleton: one toggle Tile end to end)

**Status:** ready-for-agent

- [ ] Every Layout preset renders correctly on the Panel with Tiles in the right Cells
- [ ] The owner can choose a preset and an entity per Tile using entity pickers; invalid combinations are rejected
- [ ] Editing the configuration changes the screen without reflashing
- [ ] Integration tests (fake Panel) cover each preset's pushed Layout and Tile placement
- [ ] Internal free memory during a whole-Layout push is measured and recorded in the spec's further notes or an ADR
- [ ] The Wi-Fi power-saving setting is chosen and the reason recorded, with the battery trade-off stated
