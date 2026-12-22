# Versioning

The integration and the firmware are versioned separately, both as `MAJOR.MINOR.PATCH` that only ever goes up.

| Part | Where | Where you see it |
|---|---|---|
| Integration | `version` in `custom_components/esp_touch_panel/manifest.json` | Home Assistant log at setup; integration info |
| Firmware | `fw_version` in `firmware/esp_touch_panel.yaml` | Panel device's firmware version in Home Assistant; boot log line `ESP Touch Panel firmware X.Y.Z` |
| Bluetooth proxy firmware | `fw_version` in `firmware/ble_proxy.yaml` | The proxy device's firmware version in Home Assistant; boot log line `Bluetooth proxy firmware X.Y.Z` |

Bump the part you changed, in the same commit as the change:

- **MINOR** for a new capability (a new feature) or a push-protocol change.
- **PATCH** for a fix or tweak with no new capability.
- **MAJOR** for a change that needs the other part updated at the same time (it breaks the push protocol).

Firmware and integration may differ; when a protocol change needs both, note it in the commit message. `tests/test_versions.py` checks that both are valid and that neither is lower than the last released value recorded there.

The proxy firmware is independent of the other two: bump it only when `ble_proxy.yaml` changes, and its floor is `FLOOR_BLE_PROXY` in `tests/test_versions.py`. Currently proxy firmware 0.1.0.

Current: integration 1.0.0, firmware 1.0.0, proxy firmware 0.1.1.

## v1 release

v1 is the pair **integration 1.0.0 and firmware 1.0.0** (with proxy firmware 0.1.1), published as the GitHub release `1.0.0`. The acceptance pass (see "v1 acceptance checklist" in `testing.md`) was run on integration 0.28.4, firmware 0.26.5 and proxy firmware 0.1.0 and accepted on 2026-12-21; the steps to 0.28.6 and 0.26.6 changed only comments and the integration's picture. 1.0.0 then changed how the parts are installed (the firmware as a package from the repository, the integration installing its own sentence files), checked by "Install from the repository" in `testing.md`. The known gaps accepted for v1 are in [known-gaps.md](known-gaps.md).

## Releasing

A release is one tag for a tested pair, and the tag is the integration's version with no `v` (HACS reads the tag, and the integration's `manifest.json` `version` must equal it). The firmware stubs in `firmware/example/` pin the same tag (`@1.0.0` and `ref: 1.0.0`), so the firmware a user builds always matches their integration. To release:

1. Bump whatever changed (this page's rules) and update "Current" above.
2. Check the stubs in `firmware/example/` name the tag you are about to cut.
3. Run the on-device checklist for the pair.
4. Tag the commit and publish a GitHub release with the same number; say which firmware versions it holds.

Only a pair that passed on the device gets a tag.

## History

Newest first. "Both" means the change needs the other part updated at the same time.

**Integration**

| Version | Change |
|---|---|
| 1.0.0 | Installs its own custom sentence files (`custom_sentences/`, now inside the integration) into `/config/custom_sentences/en/`, marked, refreshed on setup and removed with the last Panel; the manifest names the repository; `hacs.json`. Stored options and push protocol unchanged |
| 0.28.6 | The integration's icon and logo (`brand/`), the Panel's picture; no behaviour change |
| 0.28.5 | Comment-only tidy for v1; no behaviour change |
| 0.28.4 | Removes "Saved." from the Settings view as soon as a picker changes; page only |
| 0.28.3 | Settings pill in the theme's primary colour with a ring while open; page only |
| 0.28.2 | The header's settings button is a pill with a cog and the word Settings; page only |
| 0.28.1 | The Layout is a drop down of small pictures (`layout_shapes`, `layout_labels` in the choices); Room box renamed "Room (HA Area)", empty choice "No auto-Room switching (Std Dashboard)"; page only |
| 0.28.0 | Settings for the whole home in the Touch Panel Editor (gear button): Weather entity, Room source, Voice list, saved through `esp_touch_panel/editor/save_settings` (the Voice list keeps its ADR 0007 refusals); Configure only points to the Editor; stored options and push protocol unchanged |
| 0.27.0 | Dashboard management in the Touch Panel Editor (Dashboard card, Add tab; websocket commands `add_dashboard`, `update_dashboard`, `move_dashboard`, `remove_dashboard`); the options flow lost its Dashboard steps; stored options and push protocol unchanged |
| 0.26.1 | Arrow keys reach Clear in the colour and icon grids; page only |
| 0.26.0 | Icon grid in the Touch Panel Editor (`choices.icons` is a list of `{name, icon}`); the Icon dropdown is gone; page only |
| 0.25.1 | No colour name written beside the swatch; page only |
| 0.25.0 | Colour grid in the Touch Panel Editor (4x4 of the 16 colours); the Colour dropdown is gone; page only |
| 0.24.2 | The Editor's save replies as soon as the options are stored; the integration version is in the page URL so a new page is not served from cache |
| 0.24.1 | Fixes "Unsaved changes" and the tab dot remaining after a successful save; page only |
| 0.24.0 | The Touch Panel Editor: a sidebar page (admins only) with websocket commands `esp_touch_panel/editor/get` and `save_dashboard`; the options flow lost its Tiles step; either order of update works |
| 0.23.0 | Tile icon: `set_tile` gained `icon`. Both |
| 0.22.0 | Tile colour: `set_tile` gained `colour` and `fill`. Both |
| 0.21.1 | Nickname per Tile (pushed as the Tile's label and the Detail view's title), limit 20 characters instead of 12. Both |
| 0.19.0 | The Voice list option refuses a clash and names the entity in the way |
| 0.18.0 | Changing the Voice list releases the old list; clearing it or deleting the Panel removes only what the integration added |
| 0.17.1 | Voice list: fixes loading when the entity's aliases hold the computed-name marker; the Voice list option (alias "list" and Assist exposure) |
| 0.16.0 | List tile for a `todo` entity and its list Detail view: `set_detail` gained `items`, new `tick` action. Both |
| 0.15.0 | Timer tile: new `set_timer_tile` action and a Timer tile choice. Both |

**Panel firmware**

| Version | Change |
|---|---|
| 1.0.0 | `esp_touch_panel.yaml` is a package: its local `external_components` entry is gone, and the config you flash (`firmware/example/esp-touch-panel.yaml`) loads the components from the repository; the album art's URL (it carries a token) is no longer logged; no other behaviour change |
| 0.26.6 | Comment-only tidy for v1; no behaviour change |
| 0.26.5 | Fixes Tile 1 keeping the big icon and text after a change from the single Layout; firmware only |
| 0.26.4 | Icon and text twice the size (112 px, 36 px) on a Tile as big as the single Layout's, with a second icon font `mdi_tile_big` |
| 0.26.3 | Tile icon centred a third of the way down the Tile, text two thirds, whatever the height |
| 0.26.2 | Each line of the Tile text centred |
| 0.26.1 | Tile icon 56 px at the top, text below it, Tile text 18 px instead of 14 |
| 0.26.0 | Tile icon: `set_tile` gained `icon`; the `mdi_tile` font subset (flash) and `tile_icons.h` |
| 0.25.0 | Tile colour: `set_tile` gained `colour` and `fill` |
| 0.24.2 | Renames the `panel_text` id from `text` (reserved by ESPHome) to `name_text` |
| 0.24.1 | Wraps a label too wide for its Tile at a space, so a Nickname of up to 20 characters can take two lines |
| 0.24.0 | Nickname: unknown characters shown as `?`, the Nickname is the Timer tile's heading |
| 0.23.7 | Status bar mic icon moved between the clock and the temperature |
| 0.23.6 | LVGL draw buffer moved to PSRAM (`buffer_size: 50%`); Bluetooth iBeacon back on, so Room detection works |
| 0.23.5 | Heap report: `heap:` log lines at each boot step, at 20 s and 60 s, then every 5 minutes; no behaviour change |
| 0.23.4 | Bluetooth iBeacon and Sendspin PSRAM stacks removed (the microphone could not start); Room detection off until 0.23.6 |
| 0.23.3 | `esp32_ble: use_psram: true` |
| 0.23.2 | API encryption key read from the secret `esp_touch_panel__encryption_key` instead of `api_key` |
| 0.23.1 | Sendspin task stacks in PSRAM (the OTA rolled back to 0.22.0) |
| 0.23.0 | Room detection: iBeacon, pin icon, `touch` and `pin` events; the integration gained the Room source and a Room link per Dashboard (`set_dashboards` gained `pinned`). Both |
| 0.22.0 | List tile and its Detail view. Both |
| 0.21.0 | Timer tile and finished-timer alert. Both |
| 0.20.0 | Volume slider and icon ends in Quick settings |
| 0.19.2 | Music ducked by 30 dB instead of 8 while voice runs |
| 0.19.1 | A key or touch starts voice while the error icon is up |
| 0.19.0 | Wake word while charging, the `Wake word` dropdown, grey mic-off on battery |
| 0.18.5 | Screenshot held while the Listening screen is up |
| 0.18.4 | Screenshot's JPEG kept in PSRAM |
| 0.18.3 | Plain mic in the Status bar unless muted |
| 0.18.2 | Error shown after 5 s when Home Assistant never starts the pipeline |
| 0.18.1 | Voice speaker started before the reply arrives |
| 0.18.0 | Voice on demand, the Listening screen, Mic mute |
| 0.17.3 | Pickup wake less sensitive: 0.2 g for 300 ms |
| 0.17.2 | Saved brightness applied after start-up |
| 0.17.1 | Brightness saved on every slider change |
| 0.17.0 | Screen dim and sleep, Quick settings, wake on touch, key and pickup |
| 0.15.0 and 0.13.0 | The weather Tile and forecast arrived in these; the weather view's background needed `set_detail` to gain `condition`. Both |

**Bluetooth proxy firmware:** 0.1.1 comment-only tidy for v1; 0.1.0 first release.

Earlier versions are in the git history.
