# 05: Battery indicator

**What to build:** The Status bar shows battery percentage with a charging bolt while charging, turning red below 15%. The percentage comes from a small custom component for this repository that reads the power chip's registers, with a voltage-curve fallback because the chip's own percentage can misreport on this kind of board. Confirm whether the chip needs power-rail setup on this board.

**Blocked by:** 03 (Status bar inside the Safe area)

**Status:** done

- [x] The conversion from register values to percentage and charging state is a pure function with unit tests, including the fallback curve and the no-battery case
- [x] The Status bar shows percentage, the charging bolt appears when USB power is connected, and the indicator turns red below 15%
- [x] Readings are checked on the device across charging and discharging and compared with a known voltage
- [x] Whether rail setup is required is determined and recorded (not needed) in the hardware notes
- [x] The percentage is available to the integration for the Panel's device entry

## Comments

- 2026-11-30: Implemented: `firmware/components/axp2101_battery/` (pure `battery.h` with tests in `tests/firmware`), Status bar label, sensors exposed to Home Assistant through the native API. `esphome config` passes; a full compile could not run here (toolchain download blocked). Remaining on the device: readings vs a known voltage, red below 15%, rail-setup answer, layout of the battery text in the Status bar. Checklist in `docs/testing.md`.
- 2026-11-30: On the device: readings sane with no rail setup (3.74 V, chip 54%, discharging, no USB). No multimeter available; still to check: charging/bolt, full-charge voltage, red below 15%.
- 2026-11-30: Verified on the device: percentage and voltage readings sane (no multimeter; checked against the voltage curve and a charge cycle), bolt while charging, red fill and number (tested with a temporary 70% threshold, reverted to 15), sensors present in Home Assistant. Layout changed from the first plan: horizontal drawn battery with green/red fill, Wi-Fi as a strength icon, battery in the right corner.
