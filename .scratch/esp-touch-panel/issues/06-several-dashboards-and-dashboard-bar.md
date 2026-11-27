# 06: Several Dashboards and the Dashboard bar

**What to build:** The owner can create up to 8 Dashboards, each with a name and Layout, with the Home dashboard always present and first. The Panel shows a Dashboard bar with position dots, and swiping left or right changes Dashboard.

**Blocked by:** 02 (Full 2×2 Layouts configured in Home Assistant)

**Status:** ready-for-agent

- [ ] The owner can add, rename, reorder (except Home first) and remove Dashboards, up to a limit of 8
- [ ] Swipe left and right moves between Dashboards, and the dots show position
- [ ] Swipes do not trigger Tile taps, and taps do not trigger swipes
- [ ] Integration tests (fake Panel) cover the Dashboard limit, ordering and the pushed Dashboard list
- [ ] Verified on the device with at least three Dashboards
