# 29: Second room Bluetooth proxy

**What to build:** A small ESPHome firmware for the spare ESP32 board that makes it a Bluetooth proxy in a second Room, so Bermuda can tell which of two Rooms the Panel is in (ADR 0002, ticket 12). The firmware lives in its own file, `firmware/ble_proxy.yaml`, and has nothing to do with the Panel's firmware. `docs/rooms.md` gets the steps to flash it, give it a Home Assistant area and check Bermuda sees the Panel from both Rooms. The first Room's proxy is the owner's existing one (ticket 12 assumed two).

**Blocked by:** 12 (the Panel's beacon and Room switching)

**Status:** ready-for-agent

**The board:** the ELEGOO ESP32 DevKit V1, 30-pin version (their wiki page "First look ESP32", whose 3D model file is `esp32-30pin`). From the page's text: a dual-core 32-bit ESP32 module with Wi-Fi and Bluetooth classic plus BLE, a USB to UART bridge, USB (the page says Type-C or Micro-USB; the picture shows Micro-USB), a 5 to 12 V `Vin` pin, 3.3 V logic, UART0 on GPIO1 and GPIO3. It lists DAC pins (GPIO25 and GPIO26), which only the original ESP32 has, so this is the **original ESP32** (not an S2, S3 or C3). The pinout picture the owner supplied adds: a **Silicon Labs CP2102** USB to UART bridge, a **Micro-USB** socket (not Type-C), and `RST` and `BOOT` buttons (hold `BOOT` while plugging in or pressing `RST` if the first flash does not start on its own). The page and picture do not give the flash size, and the module under the Elegoo-marked shield is not named (expect `ESP32-WROOM-32`), so those are still unconfirmed, and Elegoo's make and model is not something Home Assistant will show: an ESPHome device shows only what its firmware says, so `ble_proxy.yaml` sets the project name and `fw_version`.

The original ESP32 is the best-supported chip for `bluetooth_proxy`, so the firmware is expected to use the ESPHome `esp32dev` board with the ESP-IDF framework. Its single radio shares time between Wi-Fi and Bluetooth, which is fine for proxying a beacon.

**To confirm the flash size and bridge chip** (from the personal computer that flashes it, since the work computer blocks some USB devices, see `docs/testing.md`): plug it in and run `esptool chip-id` and `esptool flash-id`, which print the chip (for example `ESP32-D0WD-V3`), flash size and MAC. The CP2102 may need Silicon Labs' driver on first use (the Device Builder in Chrome or Edge needs it to see the port). Note the flash size in `ble_proxy.yaml`.

Open before building: whether `docs/versioning.md` gets a third version for this file (suggested: yes, `fw_version` in `ble_proxy.yaml`, floor in `tests/test_versions.py`).

- [ ] `firmware/ble_proxy.yaml` passes `esphome config`, with `bluetooth_proxy` active, Wi-Fi from `secrets.yaml` and the API encryption key, and a `fw_version` shown in Home Assistant
- [ ] `docs/versioning.md` and `tests/test_versions.py` cover the new version (if agreed)
- [ ] `docs/rooms.md` explains flashing the board, putting it in the second Room's area, and adding the proxy to Bermuda
- [ ] `docs/testing.md` has a `## Ticket 29 checklist` stating the firmware version to install
- [ ] Verified on the device: the proxy appears in ESPHome with its area, Bermuda lists the Panel's iBeacon heard by both proxies, and the Panel's Room sensor changes when it is carried between the two Rooms
