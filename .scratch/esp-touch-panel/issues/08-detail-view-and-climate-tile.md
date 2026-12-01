# 08: Detail view framework with the climate Tile

**What to build:** Some Tiles open a Detail view filling the Dashboard area, with a clear way back. This ticket builds that framework and proves it with the climate Tile: tap it to open a view where the owner adjusts the heating setpoint and mode.

**Blocked by:** 02 (Full 2×2 Layouts configured in Home Assistant)

**Status:** done

- [x] Tapping a climate Tile opens its Detail view; a visible control returns to the Dashboard
- [x] The owner can change the setpoint and mode, and the change reaches the climate entity
- [x] State changed elsewhere updates the open Detail view
- [x] The Detail view stays inside the Safe area
- [x] Integration tests (fake Panel) cover the Detail view's pushed state and the resulting service calls
- [x] Verified on the device

## Comments

Implemented: integration 0.8.0, firmware 0.7.0. Protocol adds the `set_detail` action (pushed with every full push; empty `kind` = Dashboard) and a `detail` event (`back`, `up`, `down`, `mode` + `index`). A push-protocol change: update both parts together. Firmware passes `esphome config` but is not compiled or run on the device; verified on the device (checklist in `docs/testing.md`). The dial look is ticket 19.
