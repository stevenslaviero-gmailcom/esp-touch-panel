# The integration pushes state to the Panel; the Panel never knows entity IDs

Dashboards are built in Home Assistant, so the `esp_touch_panel` integration owns each Layout and watches the chosen entities. It pushes compact Tile state to the Panel, and the Panel reports taps back as events that the integration turns into service calls. ESPHome normally needs every Home Assistant entity declared in its YAML at compile time, which would force a reflash for every Dashboard edit.

## Considered Options

- **Entities declared in ESPHome YAML**: simplest firmware, but editing a Dashboard means recompiling and flashing, which defeats configuring it natively in Home Assistant.

## Consequences

- The Panel firmware is a generic Tile renderer; all Dashboard logic and entity knowledge live in the integration.
- The size and rate of state pushed over the ESPHome API is unproven, so a prototype of this link comes before the full integration.
