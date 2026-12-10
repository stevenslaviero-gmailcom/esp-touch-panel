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

Current: integration 0.17.0 and firmware 0.22.0 (ticket 25: the Voice list option; the integration gives the chosen to-do entity the Assist alias "list" and the Assist exposure; integration only, the firmware is unchanged. Before that ticket 16: the List tile for a `todo` entity and its list Detail view, ticked off by touch; `set_detail` gained `items` and a new `tick` detail action, so update both parts together (an old firmware shows an empty Detail view). Before that ticket 15, integration 0.15.0 and firmware 0.21.0: the Timer tile and the finished-timer alert; `set_timer_tile` is a new Panel action and the Tile settings gained a Timer tile choice, so update both parts together (an old firmware shows the Timer tile as a plain "Timers" Tile). Before that ticket 24, firmware 0.20.0: the volume slider and icon ends in Quick settings; firmware only, the integration is unchanged. Before that ticket 14; 0.19.2 ducks music by 30 dB instead of 8 while voice runs, as loud music made half the requests unrecognised; 0.19.1 lets a key or touch start voice while the error icon is up, as it was ignored for its 3 s; 0.19.0: the wake word while charging, the `Wake word` dropdown and the grey mic-off on battery; firmware only, the integration is unchanged. Before that ticket 13; 0.18.5 holds the Screenshot while the Listening screen is up, as its 350 ms capture dropped the start of replies; 0.18.4 keeps the Screenshot's JPEG in PSRAM, as copying it in the small internal heap aborted the Panel with voice running; 0.18.3 shows a plain mic in the Status bar unless muted; 0.18.2 shows the error after 5 s when Home Assistant never starts the pipeline, as disabling the device left the blue microphone on for 30 s; 0.18.1 starts the voice speaker before the reply arrives, as the start of the reply was dropped; 0.18.0 was: voice on demand, the Listening screen, Mic mute; firmware only, the integration is unchanged. Before that ticket 11; 0.17.3 makes pickup wake less sensitive, 0.2 g for 300 ms; 0.17.2 0.17.2 applies the saved brightness after start-up, as 0.17.0 and 0.17.1 lost to the display light starting at full; 0.17.1 saves the brightness on every slider change, as saving on release did not stick; 0.17.0 was: screen dim and sleep, Quick settings, wake on touch, key and pickup; firmware only, the integration is unchanged. Before that, ticket 10: the weather view's background drawn for the condition; `set_detail` gained `condition`, so update both parts together; the weather Tile and forecast arrived in 0.13.0 / 0.15.0).
