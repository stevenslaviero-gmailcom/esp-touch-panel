# Versioning

The integration and the firmware are versioned separately, both as `MAJOR.MINOR.PATCH` that only ever goes up.

| Part | Where | Where you see it |
|---|---|---|
| Integration | `version` in `custom_components/esp_touch_panel/manifest.json` | Home Assistant log at setup; integration info |
| Firmware | `fw_version` in `firmware/esp_touch_panel.yaml` | Panel device's firmware version in Home Assistant; boot log line `ESP Touch Panel firmware X.Y.Z` |

Bump the part you changed, in the same commit as the change:

- **MINOR** for a new capability (a ticket's feature) or a push-protocol change.
- **PATCH** for a fix or tweak with no new capability.
- **MAJOR** for a change that needs the other part updated at the same time (it breaks the push protocol).

Firmware and integration may differ; when a protocol change needs both, note it in the commit message. `tests/test_versions.py` checks that both are valid and that neither is lower than the last released value recorded there.

Current: integration 0.11.0 and firmware 0.13.2 (ticket 09: the media player view redesigned with a blurred background, track bar with seeking and transport buttons; `set_detail` gained `track`, `artist`, `position`, `duration` and `seekable`, so update both parts together).
