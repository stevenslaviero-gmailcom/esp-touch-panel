# 08: Detail view framework with the climate Tile

**What to build:** Some Tiles open a Detail view filling the Dashboard area, with a clear way back. This ticket builds that framework and proves it with the climate Tile: tap it to open a view where the owner adjusts the heating setpoint and mode.

**Blocked by:** 02 (Full 2×2 Layouts configured in Home Assistant)

**Status:** ready-for-agent

- [ ] Tapping a climate Tile opens its Detail view; a visible control returns to the Dashboard
- [ ] The owner can change the setpoint and mode, and the change reaches the climate entity
- [ ] State changed elsewhere updates the open Detail view
- [ ] The Detail view stays inside the Safe area
- [ ] Integration tests (fake Panel) cover the Detail view's pushed state and the resulting service calls
- [ ] Verified on the device
