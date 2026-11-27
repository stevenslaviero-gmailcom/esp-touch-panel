# 02: Full 2×2 Layouts configured in Home Assistant

**What to build:** The owner picks a Layout preset for a Dashboard and an entity for each Tile in Home Assistant settings screens, and the Panel shows it: four 1×1 Tiles, two side by side, two stacked, one two-Cell Tile beside two 1×1 Tiles (both orientations), or one Tile filling all four Cells. No reflashing is needed to change it. Also settle two open risks from the prototype: the internal-memory cost of pushing a whole Layout in one message, and the Wi-Fi power-saving setting (the prototype saw 50 to 90 ms after idle gaps).

**Blocked by:** 01 (Walking skeleton: one toggle Tile end to end)

**Status:** done

- [x] Every Layout preset renders correctly on the Panel with Tiles in the right Cells
- [x] The owner can choose (options flow) a preset and an entity per Tile using entity pickers; invalid combinations are rejected
- [x] Editing the configuration changes the screen without reflashing
- [x] Integration tests (fake Panel) cover each preset's pushed Layout and Tile placement
- [x] Internal free memory during a whole-Layout push is measured and recorded in the spec's further notes or an ADR
- [x] The Wi-Fi power-saving setting is chosen and the reason recorded, with the battery trade-off stated (ADR 0003: `light`)

## Comments

- 2026-11-27: Implemented. Presets live in `custom_components/esp_touch_panel/layout.py` (eight: four, side_by_side, stacked, big_left, big_right, big_top, big_bottom, single; "both orientations" is read as the large Tile on either side, and also on top or bottom). Config is in the entry's options (layout plus an entity per Tile), edited through an options flow (Configure on the integration); saving reloads the entry and pushes the new Layout. A push is now `set_layout` (flat Cell rectangles) followed by one `set_tile` per Tile; the firmware stays generic and positions its four Tile buttons from the rectangles.
- Fix found on the way: acking only the last message of a push let a dropped Layout go unnoticed; the controller now waits for an ack of every message. Also an offline Panel no longer waits through the ack retries.
- Still open for the owner on the device (see `docs/testing.md`, Ticket 02 checklist): the rendering of every Layout, and the internal free memory during a Layout push. The firmware logs `free_internal` and `min_free_ever` on each `set_layout` for this. Not compiled here (ESP-IDF download is blocked on this machine); `esphome config` passes, so the first Device Builder build is the first compile of the new lambda.
- 2026-11-27: Verified on the Panel. All Layouts rendered correctly with the right Tiles per Cell, taps toggled the right entity, and editing the options changed the screen without a reflash. Tap-to-update stayed quick after a minute idle on battery with `light` power save, so ADR 0003 stands.
- Memory measurement (log, ~150 Layout pushes across 1, 2, 3 and 4 Tile Layouts): internal free heap 128 to 134 KB at each `set_layout`, against about 141 KB at boot before any push. A whole-Layout push costs a few KB at most and nothing is retained. `min_free_ever` includes PSRAM (about 8.5 MB), so it is not a measure of internal memory. The reading is taken when the Layout is applied, not the peak while the message is received.
- Not caused by this work: the "Office Echo Camera enabled" entity flaps to Unavailable every second or two after a tap.
- Follow-ups to watch (not blocking): a one-off LVGL deprecation warning appeared on the first Layout change (the log shows only its tail, so the cause is unknown), and one LVGL operation took 96 ms on a Layout switch. Every entity change still resends the Layout and all Tiles; fine at this latency, but push only the changed Tile if it ever feels slow.
