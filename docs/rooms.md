# Room detection (ADR 0002)

The Panel broadcasts an iBeacon; Bermuda in Home Assistant works out the Room from the Bluetooth proxies that hear it. The Panel never scans.

## Set up

1. **Two ESPHome Bluetooth proxies**, one in each Room to detect, each in its Home Assistant area (Settings, Devices & services, ESPHome, the proxy device, set its area). Proxies need `bluetooth_proxy` in their ESPHome config. If you have a spare ESP32, `firmware/ble_proxy.yaml` is ready-made for the second Room (use it through the stub `firmware/example/ble-proxy.yaml`): see below.
2. **Install Bermuda** (HACS: Bermuda BLE Trilateration) and add it.
3. **Tell Bermuda the Panel's beacon.** The firmware (0.23.0 or newer) advertises iBeacon UUID `6f0e5a1c-3b7d-4c2e-9a48-1d5e7b9c2f30`, major 1, minor 1 (a project default, not a secret; substitution `beacon_uuid` in `firmware/esp_touch_panel.yaml`). In Bermuda's options, add that iBeacon UUID as a tracked device. Bermuda creates a sensor named like `sensor.<name>_area`, whose state is the area the device is in.
4. **Touch Panel Editor → Settings (gear, top right) → Room source**: pick that area sensor.
5. **Link Dashboards**: in the Touch Panel Editor (sidebar), open the Dashboard and choose its Room (an area). Home cannot be linked: it shows when no Room is detected.

## Behaviour

- The Status bar shows the detected Room's name at once; `Home` when there is none.
- After a change of Room the Panel switches to that Room's Dashboard once it has gone 5 seconds without touch. Any touch restarts the wait.
- A Room with no linked Dashboard, or no Room (the source is `unknown`, `unavailable` or `not_home`), shows Home.
- The pin icon (bottom right) holds the current Dashboard: tap it, it turns amber, and a change of Room no longer switches. Tap it again to release; the Dashboard stays where it is until the next change of Room.
- Swiping to another Dashboard by hand is not undone while the Room stays the same.

The Room's name is matched to the area by the sensor's `area_id` attribute if it has one, otherwise by the area's name (ignoring case).

## The second Room's proxy (`firmware/ble_proxy.yaml`)

For the Elegoo ESP32 DevKit V1 (original ESP32, 4 MB flash, CP2102 USB bridge, Micro-USB). Any original ESP32 board works. Flash it from a computer with USB access.

1. **Secrets.** The ESPHome secrets are shared with the Panel (`wifi_ssid`, `wifi_password`, `fallback_password`, `api_key`). Home Assistant can adopt the proxy with the same `api_key`.
2. **First flash by cable.** Copy [`firmware/example/ble-proxy.yaml`](../firmware/example/ble-proxy.yaml) to your ESPHome configuration folder (`docs/flashing.md` says what to change if you forked the repository), plug the board in with a Micro-USB data cable (the CP2102 may need Silicon Labs' driver), and install it from the ESPHome Device Builder, or from a terminal with `esphome run ble-proxy.yaml`. Pick the serial port. If the flash does not start, hold `BOOT` while plugging in (or while pressing `RST`) and release once it starts. Later updates go over Wi-Fi.
3. **Adopt it.** Settings, Devices & services: the proxy appears as an ESPHome device `Bluetooth Proxy 2` (firmware `esp_touch_panel.ble_proxy` 0.1.0 or newer); confirm it with the same `api_key`.
4. **Give it the second Room's area** (the device's area, which is what Bermuda reads). Put it in that Room and power it from USB.
5. **Check Bermuda.** In Bermuda's device list, the Panel's iBeacon shows readings from both proxies; carry the Panel from one Room to the other and the area sensor changes.

The proxy has nothing to do with the Panel's firmware; its version (`fw_version` in `ble_proxy.yaml`) is separate (`docs/versioning.md`).
