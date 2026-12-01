# 07: Sensor and scene/script Tiles

**What to build:** A sensor Tile shows an entity's value with its label and does nothing on tap. A scene or script Tile runs the scene or script on tap.

**Blocked by:** 02 (Full 2×2 Layouts configured in Home Assistant)

**Status:** ready-for-agent (code done; device check pending)

- [x] A sensor Tile shows the live value and unit and updates when the sensor changes
- [x] Unavailable or missing entities show a clear unavailable state on the Tile
- [x] A scene or script Tile runs it on a single tap
- [x] Integration tests (fake Panel) cover value pushes and the tap-to-service-call mapping
- [ ] Verified on the device
