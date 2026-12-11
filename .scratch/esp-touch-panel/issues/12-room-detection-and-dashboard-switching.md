# 12: Room detection and Dashboard switching

**What to build:** The Panel broadcasts an iBeacon; Bermuda, with two ESPHome Bluetooth proxies, works out the Room (ADR 0002). Each Dashboard can be linked to a Room. When the Room changes, the Panel switches to that Room's Dashboard after about 5 seconds without touch, unless the current Dashboard is Pinned; with no Room detected it shows the Home dashboard. The Status bar shows the Room name. This ticket includes a first check that Bluetooth, the screen and Wi-Fi fit in memory together.

**Blocked by:** 03 (Status bar inside the Safe area), 06 (Several Dashboards and the Dashboard bar). The walk-between-Rooms check also waits for 29 (the second Room's Bluetooth proxy); the memory run and pin check need only the Panel.

**Status:** needs-info

- [x] A Dashboard can be linked to a Room in Home Assistant
- [ ] Walking between the two proxy Rooms switches the Dashboard, but only after 5 seconds of no touch (needs the second proxy: ticket 29)
- [ ] Tapping the pin icon holds the current Dashboard until unpinned
- [x] With no Room detected the Home dashboard shows
- [x] The Status bar shows the detected Room
- [x] Integration tests (fake Panel and fake Room source) cover switching, the delay, Pin and fallback
- [ ] Memory with the beacon running is measured and recorded; the Panel does not restart over a 30-minute run

## Comments

- 2026-12-10: Implemented (integration 0.20.0, firmware 0.23.0). The integration owns it all (ADR 0001): the owner picks a **Room source** sensor in Configure (Bermuda's Area sensor for the Panel's beacon) and may link each Dashboard other than Home to a Home Assistant area. The source's state is the Room's name, matched to an area by the source's `area_id` attribute or by name (ignoring case); `unknown`, `unavailable`, `not_home` and empty mean no Room. A change of Room is shown in the Status bar at once and switches the Dashboard after 5 s with no touch (any tap, swipe, Detail control or the firmware's new once-a-second `touch` event restarts the wait); a Detail view open on the Dashboard being left is closed. A Room with no linked Dashboard, or no Room, shows Home. Pinned (the pin icon, bottom right of the Dashboard bar strip, sends `pin`; the integration toggles and pushes `pinned` in `set_dashboards`) holds the Dashboard; unpinning leaves it where it is until the next change of Room. A swipe is not undone while the Room stays the same. At start-up an already detected Room is shown without waiting. Firmware advertises an iBeacon (`esp32_ble_beacon`, UUID in `beacon_uuid`); `docs/rooms.md` says how to set up Bermuda.
- Open, needs the device: walking between the two proxy Rooms, and the memory measurement with the beacon running and a 30 minute run without a restart (the last checkbox; not done: it needs the Panel). Checklist in `docs/testing.md`. Firmware compiled; not run on the device.
- Review notes: Pinned is not saved, so a Home Assistant restart unpins (accepted). The touch report fires on touch-down events only, so a finger held still for over 5 s may not renew the wait; check on the device.
- 2026-12-10: Split out the second proxy as ticket 29 (the spare board needs its own firmware). Everything else here is committed; remaining checks are on the device.
- 2026-12-11: On the device, Bluetooth does not fit. With `esp32_ble_beacon` the internal heap went from about 65 KB at the end of setup to under 3 KB, so the microphone task failed to start every second and the Panel crashed when Home Assistant connected (firmware 0.23.0 crashed at boot and the OTA rolled back; 0.23.1 Sendspin task stacks in PSRAM and 0.23.3 `esp32_ble use_psram` did not free enough). Firmware 0.23.4 removes the beacon so the Panel works again (pin icon and touch reports stay). Open: free about 70 KB of internal RAM (candidates: Wi-Fi/lwip buffers, captive portal, web OTA, a heap breakdown), or choose another way to detect the Room (revisit ADR 0002). The integration side (0.20.0) is unchanged and still works with any Room source sensor.
