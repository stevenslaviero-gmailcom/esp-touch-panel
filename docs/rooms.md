# Room detection (ticket 12, ADR 0002)

> **Not working yet (2026-12-11).** Firmware 0.23.4 no longer advertises the iBeacon: with Bluetooth on, internal RAM fell from 65 KB to under 3 KB at boot (microphone task could not start, crash when Home Assistant connected; `use_psram` and PSRAM task stacks did not help). Everything below is the design, not the current firmware.

The Panel broadcasts an iBeacon; Bermuda in Home Assistant works out the Room from the Bluetooth proxies that hear it. The Panel never scans.

## Set up

1. **Two ESPHome Bluetooth proxies**, one in each Room to detect, each in its Home Assistant area (Settings, Devices & services, ESPHome, the proxy device, set its area). Proxies need `bluetooth_proxy` in their ESPHome config. If you have a spare ESP32, `firmware/ble_proxy.yaml` is ready-made for the second Room: see below.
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

## The second Room's proxy (`firmware/ble_proxy.yaml`)

For the Elegoo ESP32 DevKit V1 (original ESP32, 4 MB flash, CP2102 USB bridge, Micro-USB). Any original ESP32 board works. Do this from the personal computer: the work computer blocks some USB devices.

1. **Secrets.** `firmware/secrets.yaml` is shared with the Panel (`wifi_ssid`, `wifi_password`, `fallback_password`, `api_key`). Home Assistant can adopt the proxy with the same `api_key`.
2. **First flash by cable.** Plug the board in with a Micro-USB data cable (the CP2102 may need Silicon Labs' driver). Then:
   ```bash
   cd firmware
   ../.venv-esphome/bin/esphome run ble_proxy.yaml
   ```
   Pick the serial port. If the flash does not start, hold `BOOT` while plugging in (or while pressing `RST`) and release once it starts. Later updates go over Wi-Fi.
3. **Adopt it.** Settings, Devices & services: the proxy appears as an ESPHome device `Bluetooth Proxy 2` (firmware `esp_touch_panel.ble_proxy` 0.1.0 or newer); confirm it with the same `api_key`.
4. **Give it the second Room's area** (the device's area, which is what Bermuda reads). Put it in that Room and power it from USB.
5. **Check Bermuda.** In Bermuda's device list, the Panel's iBeacon shows readings from both proxies; carry the Panel from one Room to the other and the area sensor changes.

The proxy has nothing to do with the Panel's firmware; its version (`fw_version` in `ble_proxy.yaml`) is separate (`docs/versioning.md`).
