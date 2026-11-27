# The integration pushes state to the Panel; the Panel never knows entity IDs

Dashboards are built in Home Assistant, so the `esp_touch_panel` integration owns each Layout and watches the chosen entities. It pushes compact Tile state to the Panel, and the Panel reports taps back as events that the integration turns into service calls. ESPHome normally needs every Home Assistant entity declared in its YAML at compile time, which would force a reflash for every Dashboard edit.

## Considered Options

- **Entities declared in ESPHome YAML**: simplest firmware, but editing a Dashboard means recompiling and flashing, which defeats configuring it natively in Home Assistant.

## Consequences

- The Panel firmware is a generic Tile renderer; all Dashboard logic and entity knowledge live in the integration.
- Prototype result (2026-11-27, branch `prototype/push-link`): the mechanism works. ESPHome user-defined actions accepted pushes of up to 32 KB in one message (49 ms round trip), 200 back-to-back Tile updates were all applied (about 70 per second), and a tap reached the harness and the answer was applied in about 20 to 25 ms. A single Tile round trip is about 10 ms with the Wi-Fi radio awake and 50 to 90 ms after idle gaps (Wi-Fi power saving). The Panel keeps no Layout across a reboot, so the integration must resend the full Layout whenever the Panel connects.
