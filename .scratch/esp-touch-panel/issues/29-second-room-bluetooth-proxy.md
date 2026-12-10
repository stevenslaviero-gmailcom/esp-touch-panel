# 29: Second room Bluetooth proxy

**What to build:** A small ESPHome firmware for the spare ESP32 board that makes it a Bluetooth proxy in a second Room, so Bermuda can tell which of two Rooms the Panel is in (ADR 0002, ticket 12). The firmware lives in its own file, `firmware/ble_proxy.yaml`, and has nothing to do with the Panel's firmware. `docs/rooms.md` gets the steps to flash it, give it a Home Assistant area and check Bermuda sees the Panel from both Rooms. The first Room's proxy is the owner's existing one (ticket 12 assumed two).

**Blocked by:** 12 (the Panel's beacon and Room switching)

**Status:** needs-info

Open before building: which board this is (chip, USB or UART flashing, any display or LED to ignore), and whether `docs/versioning.md` gets a third version for this file (suggested: yes, `fw_version` in `ble_proxy.yaml`, floor in `tests/test_versions.py`).

- [ ] `firmware/ble_proxy.yaml` passes `esphome config`, with `bluetooth_proxy` active, Wi-Fi from `secrets.yaml` and the API encryption key, and a `fw_version` shown in Home Assistant
- [ ] `docs/versioning.md` and `tests/test_versions.py` cover the new version (if agreed)
- [ ] `docs/rooms.md` explains flashing the board, putting it in the second Room's area, and adding the proxy to Bermuda
- [ ] `docs/testing.md` has a `## Ticket 29 checklist` stating the firmware version to install
- [ ] Verified on the device: the proxy appears in ESPHome with its area, Bermuda lists the Panel's iBeacon heard by both proxies, and the Panel's Room sensor changes when it is carried between the two Rooms
