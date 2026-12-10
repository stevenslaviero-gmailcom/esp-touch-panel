# Room detection (ticket 12, ADR 0002)

The Panel broadcasts an iBeacon; Bermuda in Home Assistant works out the Room from the Bluetooth proxies that hear it. The Panel never scans.

## Set up

1. **Two ESPHome Bluetooth proxies**, one in each Room to detect, each in its Home Assistant area (Settings, Devices & services, ESPHome, the proxy device, set its area). Proxies need `bluetooth_proxy` in their ESPHome config.
2. **Install Bermuda** (HACS: Bermuda BLE Trilateration) and add it.
3. **Tell Bermuda the Panel's beacon.** The firmware (0.23.0 or newer) advertises iBeacon UUID `6f0e5a1c-3b7d-4c2e-9a48-1d5e7b9c2f30`, major 1, minor 1 (substitution `beacon_uuid` in `firmware/esp_touch_panel.yaml`). In Bermuda's options, add that iBeacon UUID as a tracked device. Bermuda creates a sensor named like `sensor.<name>_area`, whose state is the area the device is in.
4. **Configure → Room source** in the ESP Touch Panel integration: pick that area sensor.
5. **Link Dashboards**: Configure, edit a Dashboard, choose its Room (an area). Home cannot be linked: it shows when no Room is detected.

## Behaviour

- The Status bar shows the detected Room's name at once; `Home` when there is none.
- After a change of Room the Panel switches to that Room's Dashboard once it has gone 5 seconds without touch. Any touch restarts the wait.
- A Room with no linked Dashboard, or no Room (the source is `unknown`, `unavailable` or `not_home`), shows Home.
- The pin icon (bottom right) holds the current Dashboard: tap it, it turns amber, and a change of Room no longer switches. Tap it again to release; the Dashboard stays where it is until the next change of Room.
- Swiping to another Dashboard by hand is not undone while the Room stays the same.

The Room's name is matched to the area by the sensor's `area_id` attribute if it has one, otherwise by the area's name (ignoring case).
