"""Constants for the ESP Touch Panel integration."""

DOMAIN = "esp_touch_panel"

CONF_PANEL_NAME = "panel_name"  # ESPHome node name of the Panel
CONF_ENTITY_ID = "entity_id"  # legacy (ticket 01): entity shown on Tile 1
CONF_LAYOUT = "layout"  # option: Layout preset name
CONF_TILES = "tiles"  # option: entity per Tile, in Tile order (None = not set)

DEFAULT_PANEL_NAME = "esp-touch-panel"
