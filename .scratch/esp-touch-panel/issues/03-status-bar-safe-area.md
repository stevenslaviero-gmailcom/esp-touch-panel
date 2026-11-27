# 03: Status bar inside the Safe area

**What to build:** The Status bar shows the Room name, the time, weather and temperature, and Wi-Fi, all clear of the rounded display corners. Also confirm the bottom Tiles and the bottom of the screen are not clipped at the corners, and that touch registers along the very bottom edge (earlier logs showed no touch below about y=381).

**Blocked by:** 01 (Walking skeleton: one toggle Tile end to end)

**Status:** ready-for-agent

- [ ] Status bar items are fully readable at both top corners (nothing clipped)
- [ ] Room name, time, weather with temperature, and Wi-Fi strength show real values (Room shows the Home placeholder until room detection exists)
- [ ] The inset value is tuned on the device and recorded in the hardware notes
- [ ] Bottom corners and the bottom Tiles are checked for clipping, and any fixes are made
- [ ] Touch is tested at the bottom-left, bottom-centre and bottom-right edges and the result is recorded
- [ ] Integration tests (fake Panel) cover the Status bar values pushed
