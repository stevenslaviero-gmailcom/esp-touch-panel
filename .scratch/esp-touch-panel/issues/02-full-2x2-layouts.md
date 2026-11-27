# 02: Full 2×2 Layouts configured in Home Assistant

**What to build:** The owner picks a Layout preset for a Dashboard and an entity for each Tile in Home Assistant settings screens, and the Panel shows it: four 1×1 Tiles, two side by side, two stacked, one two-Cell Tile beside two 1×1 Tiles (both orientations), or one Tile filling all four Cells. No reflashing is needed to change it. Also settle two open risks from the prototype: the internal-memory cost of pushing a whole Layout in one message, and the Wi-Fi power-saving setting (the prototype saw 50 to 90 ms after idle gaps).

**Blocked by:** 01 (Walking skeleton: one toggle Tile end to end)

**Status:** ready-for-human

- [ ] Every Layout preset renders correctly on the Panel with Tiles in the right Cells
- [x] The owner can choose (options flow; verified by tests, not yet on the Home Assistant UI) a preset and an entity per Tile using entity pickers; invalid combinations are rejected
- [ ] Editing the configuration changes the screen without reflashing
- [x] Integration tests (fake Panel) cover each preset's pushed Layout and Tile placement
- [ ] Internal free memory during a whole-Layout push is measured and recorded in the spec's further notes or an ADR
- [x] The Wi-Fi power-saving setting is chosen and the reason recorded, with the battery trade-off stated (ADR 0003: `light`)

## Comments

- 2026-11-27: Implemented. Presets live in `custom_components/esp_touch_panel/layout.py` (eight: four, side_by_side, stacked, big_left, big_right, big_top, big_bottom, single; "both orientations" is read as the large Tile on either side, and also on top or bottom). Config is in the entry's options (layout plus an entity per Tile), edited through an options flow (Configure on the integration); saving reloads the entry and pushes the new Layout. A push is now `set_layout` (flat Cell rectangles) followed by one `set_tile` per Tile; the firmware stays generic and positions its four Tile buttons from the rectangles.
- Fix found on the way: acking only the last message of a push let a dropped Layout go unnoticed; the controller now waits for an ack of every message. Also an offline Panel no longer waits through the ack retries.
- Still open for the owner on the device (see `docs/testing.md`, Ticket 02 checklist): the rendering of every Layout, and the internal free memory during a Layout push. The firmware logs `free_internal` and `min_free_ever` on each `set_layout` for this. Not compiled here (ESP-IDF download is blocked on this machine); `esphome config` passes, so the first Device Builder build is the first compile of the new lambda.
