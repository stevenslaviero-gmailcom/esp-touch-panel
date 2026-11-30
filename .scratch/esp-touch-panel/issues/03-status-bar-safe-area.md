# 03: Status bar inside the Safe area

**What to build:** The Status bar shows the Room name, the time, weather and temperature, and Wi-Fi, all clear of the rounded display corners. Also confirm the bottom Tiles and the bottom of the screen are not clipped at the corners, and that touch registers along the very bottom edge (earlier logs showed no touch below about y=381).

**Blocked by:** 01 (Walking skeleton: one toggle Tile end to end)

**Status:** done

- [x] Status bar items are fully readable at both top corners (nothing clipped)
- [x] Room name, time, weather (as an icon) with temperature, and Wi-Fi strength show real values (Room shows the Home placeholder until room detection exists)
- [x] The inset value is tuned on the device and recorded in the hardware notes
- [x] Bottom corners and the bottom Tiles are checked for clipping, and any fixes are made
- [x] Touch is tested at the bottom-left, bottom-centre and bottom-right edges and the result is recorded
- [x] Integration tests (fake Panel) cover the Status bar values pushed

## Comments

- 2026-11-27: Implemented. The integration pushes `set_status` (room `Home`, weather condition, temperature) from an optional weather entity chosen under Configure; the Panel reads time and Wi-Fi strength itself. The battery placeholder is removed (ticket 05).
- 2026-11-30: Verified on the Panel: inset 44 px is clear of the top corners, bottom Tiles are not clipped, bottom-edge touch works (highest y 479). Recorded in `docs/hardware.md`.
- 2026-11-30: Owner asked for a weather icon rather than words. The integration now pushes the raw HA condition and the firmware maps it to a Material Design Icons glyph. Not yet seen on the device: the real values and icon layout (see the ticket 03 checklist in `docs/testing.md`).
- 2026-11-30: Verified on the Panel: room, time, temperature, weather icon and Wi-Fi all show real values, in the order time, temperature, icon, Wi-Fi (icon moved right of the temperature after a first look). Closed.
