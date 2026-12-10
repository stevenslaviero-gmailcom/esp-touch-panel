# 29: Second room Bluetooth proxy

**What to build:** A small ESPHome firmware for the spare ESP32 board that makes it a Bluetooth proxy in a second Room, so Bermuda can tell which of two Rooms the Panel is in (ADR 0002, ticket 12). The firmware lives in its own file, `firmware/ble_proxy.yaml`, and has nothing to do with the Panel's firmware. `docs/rooms.md` gets the steps to flash it, give it a Home Assistant area and check Bermuda sees the Panel from both Rooms. The first Room's proxy is the owner's existing one (ticket 12 assumed two).

**Blocked by:** 12 (the Panel's beacon and Room switching)

**Status:** needs-info

**The board:** an ELEGOO ESP32 board from their "First look ESP32" wiki page (https://wiki.elegoo.com/en/oshw-getting-started-&-kits/first-look-esp32). The page is rendered by JavaScript and could not be read automatically, so the exact model is **not confirmed**. Elegoo's ESP32 development boards are normally the original ESP32 (ESP32-WROOM-32 module, dual core, Bluetooth classic and BLE) with a USB serial chip (commonly CP2102) and a 30 or 38 pin header; treat that as a guess until checked. The original ESP32 is the best-supported chip for `bluetooth_proxy`, so the firmware is expected to use the ESPHome `esp32dev` board with the ESP-IDF framework.

**To confirm what it is** (from the personal computer that flashes it, since the work computer blocks some USB devices, see `docs/testing.md`): plug it in and run `esptool chip-id` (or open the Device Builder's first install in Chrome), which prints the chip (for example `ESP32-D0WD-V3`), its flash size and its MAC. Home Assistant will not name the make and model by itself: the ESPHome device shows only what the firmware says, which `ble_proxy.yaml` will set (project name, `fw_version`). Read the module's can (the metal shield) for `ESP32-WROOM-32` and the printed silkscreen for the pin count.

Open before building: the chip, flash size and USB serial chip once read from the board (an ESP32-S3 or C3 would change `board`, framework and Bluetooth limits), and whether `docs/versioning.md` gets a third version for this file (suggested: yes, `fw_version` in `ble_proxy.yaml`, floor in `tests/test_versions.py`).

- [ ] `firmware/ble_proxy.yaml` passes `esphome config`, with `bluetooth_proxy` active, Wi-Fi from `secrets.yaml` and the API encryption key, and a `fw_version` shown in Home Assistant
- [ ] `docs/versioning.md` and `tests/test_versions.py` cover the new version (if agreed)
- [ ] `docs/rooms.md` explains flashing the board, putting it in the second Room's area, and adding the proxy to Bermuda
- [ ] `docs/testing.md` has a `## Ticket 29 checklist` stating the firmware version to install
- [ ] Verified on the device: the proxy appears in ESPHome with its area, Bermuda lists the Panel's iBeacon heard by both proxies, and the Panel's Room sensor changes when it is carried between the two Rooms
