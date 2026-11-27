# 05: Battery indicator

**What to build:** The Status bar shows battery percentage with a charging bolt while charging, turning red below 15%. The percentage comes from a small custom component for this repository that reads the power chip's registers, with a voltage-curve fallback because the chip's own percentage can misreport on this kind of board. Confirm whether the chip needs power-rail setup on this board.

**Blocked by:** 03 (Status bar inside the Safe area)

**Status:** ready-for-agent

- [ ] The conversion from register values to percentage and charging state is a pure function with unit tests, including the fallback curve and the no-battery case
- [ ] The Status bar shows percentage, the charging bolt appears when USB power is connected, and the indicator turns red below 15%
- [ ] Readings are checked on the device across charging and discharging and compared with a known voltage
- [ ] Whether rail setup is required is determined and recorded in the hardware notes
- [ ] The percentage is available to the integration for the Panel's device entry
