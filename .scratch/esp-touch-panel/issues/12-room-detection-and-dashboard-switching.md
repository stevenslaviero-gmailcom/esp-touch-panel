# 12: Room detection and Dashboard switching

**What to build:** The Panel broadcasts an iBeacon; Bermuda, with two ESPHome Bluetooth proxies, works out the Room (ADR 0002). Each Dashboard can be linked to a Room. When the Room changes, the Panel switches to that Room's Dashboard after about 5 seconds without touch, unless the current Dashboard is Pinned; with no Room detected it shows the Home dashboard. The Status bar shows the Room name. This ticket includes a first check that Bluetooth, the screen and Wi-Fi fit in memory together.

**Blocked by:** 03 (Status bar inside the Safe area), 06 (Several Dashboards and the Dashboard bar)

**Status:** ready-for-agent

- [ ] A Dashboard can be linked to a Room in Home Assistant
- [ ] Walking between the two proxy Rooms switches the Dashboard, but only after 5 seconds of no touch
- [ ] Tapping the pin icon holds the current Dashboard until unpinned
- [ ] With no Room detected the Home dashboard shows
- [ ] The Status bar shows the detected Room
- [ ] Integration tests (fake Panel and fake Room source) cover switching, the delay, Pin and fallback
- [ ] Memory with the beacon running is measured and recorded; the Panel does not restart over a 30-minute run
