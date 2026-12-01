# 06: Several Dashboards and the Dashboard bar

**What to build:** The owner can create up to 8 Dashboards, each with a name and Layout, with the Home dashboard always present and first. The Panel shows a Dashboard bar with position dots, and swiping left or right changes Dashboard.

**Blocked by:** 02 (Full 2×2 Layouts configured in Home Assistant)

**Status:** done

- [x] The owner can add, rename, reorder (except Home first) and remove Dashboards, up to a limit of 8
- [x] Swipe left and right moves between Dashboards, and the dots show position
- [x] Swipes do not trigger Tile taps, and taps do not trigger swipes
- [x] Integration tests (fake Panel) cover the Dashboard limit, ordering and the pushed Dashboard list
- [x] Verified on the device with at least three Dashboards

## Comments

- 2026-11-30: Implemented. Options hold `dashboards: [{name, layout, tiles}]` (Home first; old single-Layout options read as Home). Configure is now a menu: add, edit/rename, remove, reorder, weather; Home cannot be removed or moved; 8 max. The integration owns the current Dashboard: the Panel reports `swipe` (left = next, right = previous, no wrap) and gets the Dashboard's Layout and Tiles plus `set_dashboards` (names, current), pushed after the Tiles; taps carry the Dashboard index and stale ones are ignored. Firmware draws dots and tells taps from swipes by finger travel.
- Not compiled here: `esphome config` passes.
- 2026-12-01: Verified on the Panel with three Dashboards (firmware 0.6.2). LVGL's gesture event never fired on this touch panel, so swipes are now judged from press-to-release travel (50 px sideways); short flicks respond well. Taps, swipes, the end stops and the Home house dot all behave.
