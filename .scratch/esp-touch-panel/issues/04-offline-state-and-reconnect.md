# 04: Offline state and reconnect

**What to build:** When Home Assistant is unreachable the Panel keeps the last known state, greyed out, shows an offline icon in the Status bar, and ignores taps. When Home Assistant returns, the Panel reconnects by itself and every Tile refreshes. This covers a Home Assistant restart and a Panel reboot.

**Blocked by:** 03 (Status bar inside the Safe area)

**Status:** done

- [x] With Home Assistant stopped, Tiles stay visible, greyed, with the offline icon, and taps do nothing
- [x] When Home Assistant returns, the Panel recovers without a reboot and Tiles show current state
- [x] A Panel reboot recovers to the correct Dashboard and state
- [x] Integration tests (fake Panel) cover drop, reconnect and the full resend
- [x] Behaviour is verified on the device and a log is returned

## Comments

- 2026-11-30: Implemented, not yet seen on the device (checklist in `docs/testing.md`). Firmware: `on_client_disconnected` greys the Tiles (40% opacity), removes their clickable flag and shows a warning icon left of the clock; the first push after a reconnect (`set_layout`, `set_status` or `set_tile`) clears it. The Panel boots in the offline look. `api.reboot_timeout` is off so a long outage does not reboot the Panel and lose the last state. `have_state` resets on disconnect so the needs-state handshake repeats after a Home Assistant restart. The integration needed no change: `tests/test_offline.py` pins that it resends Layout, Status bar and every Tile on each connect, survives changes made while offline, and recovers from a drop mid-push. Firmware config validates with ESPHome; a full compile could not run in this sandbox (ESP-IDF download blocked), so the Device Builder compile is still to be confirmed. The first three boxes and the device-verification box stay open until then.
- 2026-11-30: Verified on the Panel by the owner: offline look (greyed Tiles, ignored taps, warning icon), recovery on reconnect and on a Home Assistant restart, and recovery after a Panel reboot. The device build compiled and ran. Closed.
