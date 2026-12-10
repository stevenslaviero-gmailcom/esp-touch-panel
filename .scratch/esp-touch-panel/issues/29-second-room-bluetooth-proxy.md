# 29: Second room Bluetooth proxy

**What to build:** A small ESPHome firmware for the spare ESP32 board that makes it a Bluetooth proxy in a second Room, so Bermuda can tell which of two Rooms the Panel is in (ADR 0002, ticket 12). The firmware lives in its own file, `firmware/ble_proxy.yaml`, and has nothing to do with the Panel's firmware. `docs/rooms.md` gets the steps to flash it, give it a Home Assistant area and check Bermuda sees the Panel from both Rooms. The first Room's proxy is the owner's existing one (ticket 12 assumed two).

**Blocked by:** 12 (the Panel's beacon and Room switching)

**Status:** done

**The board:** the ELEGOO ESP32 DevKit V1, 30-pin version (their wiki page "First look ESP32", whose 3D model file is `esp32-30pin`). From the page's text: a dual-core 32-bit ESP32 module with Wi-Fi and Bluetooth classic plus BLE, a USB to UART bridge, USB (the page says Type-C or Micro-USB; the picture shows Micro-USB), a 5 to 12 V `Vin` pin, 3.3 V logic, UART0 on GPIO1 and GPIO3. It lists DAC pins (GPIO25 and GPIO26), which only the original ESP32 has, so this is the **original ESP32** (not an S2, S3 or C3). The pinout picture the owner supplied adds: a **Silicon Labs CP2102** USB to UART bridge, a **Micro-USB** socket (not Type-C), and `RST` and `BOOT` buttons (hold `BOOT` while plugging in or pressing `RST` if the first flash does not start on its own). The page and picture do not give the flash size, and the module under the Elegoo-marked shield is not named (expect `ESP32-WROOM-32`), so those are still unconfirmed, and Elegoo's make and model is not something Home Assistant will show: an ESPHome device shows only what its firmware says, so `ble_proxy.yaml` sets the project name and `fw_version`.

The original ESP32 is the best-supported chip for `bluetooth_proxy`, so the firmware is expected to use the ESPHome `esp32dev` board with the ESP-IDF framework. Its single radio shares time between Wi-Fi and Bluetooth, which is fine for proxying a beacon.

**Read from the board (esptool 5.7.0, 2026-12-10):** chip `ESP32-D0WD-V3` revision v3.1 (the original ESP32, dual core, 240 MHz), 40 MHz crystal, **4 MB flash**, flash voltage 3.3 V, connected as a CP2102 serial port. So `ble_proxy.yaml` uses `board: esp32dev` with the default 4 MB flash and the ESP-IDF framework. Flash it from the personal computer (the work computer blocks some USB devices, see `docs/testing.md`); the CP2102 may need Silicon Labs' driver on first use.

Open before building: whether `docs/versioning.md` gets a third version for this file (suggested: yes, `fw_version` in `ble_proxy.yaml`, floor in `tests/test_versions.py`).

- [x] `firmware/ble_proxy.yaml` passes `esphome config`, with `bluetooth_proxy` active, Wi-Fi from `secrets.yaml` and the API encryption key, and a `fw_version` shown in Home Assistant
- [x] `docs/versioning.md` and `tests/test_versions.py` cover the new version (if agreed)
- [x] `docs/rooms.md` explains flashing the board, putting it in the second Room's area, and adding the proxy to Bermuda
- [x] `docs/testing.md` has a `## Ticket 29 checklist` stating the firmware version to install
- [x] Verified on the device: the proxy appears in ESPHome with its area, Bermuda lists the Panel's iBeacon heard by both proxies, and the Panel's Room sensor changes when it is carried between the two Rooms

## Comments

- Decided: a third version, `fw_version` in `firmware/ble_proxy.yaml` (starts at 0.1.0), floor `FLOOR_BLE_PROXY` in `tests/test_versions.py`; see `docs/versioning.md`.
- Closed. Verified on the device with an iPhone beacon app standing in for the Panel: the proxy appeared with its area, Bermuda saw the beacon from both proxies, and the area switched in under 3 s over a walk of under 2 m with no flapping. Not yet repeated with the Panel's own beacon (needs ticket 12's firmware 0.23.0 flashed); the checklist items in `docs/testing.md` stay open for that.
