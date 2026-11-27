# 04: Offline state and reconnect

**What to build:** When Home Assistant is unreachable the Panel keeps the last known state, greyed out, shows an offline icon in the Status bar, and ignores taps. When Home Assistant returns, the Panel reconnects by itself and every Tile refreshes. This covers a Home Assistant restart and a Panel reboot.

**Blocked by:** 03 (Status bar inside the Safe area)

**Status:** ready-for-agent

- [ ] With Home Assistant stopped, Tiles stay visible, greyed, with the offline icon, and taps do nothing
- [ ] When Home Assistant returns, the Panel recovers without a reboot and Tiles show current state
- [ ] A Panel reboot recovers to the correct Dashboard and state
- [ ] Integration tests (fake Panel) cover drop, reconnect and the full resend
- [ ] Behaviour is verified on the device and a log is returned
