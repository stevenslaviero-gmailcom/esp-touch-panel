"""Constants for the ESP Touch Panel integration."""

DOMAIN = "esp_touch_panel"

CONF_PANEL_NAME = "panel_name"  # ESPHome node name of the Panel
CONF_ENTITY_ID = "entity_id"  # legacy (ticket 01): entity shown on Tile 1
CONF_LAYOUT = "layout"  # option: Layout preset name
CONF_WEATHER = "weather"  # option: weather entity shown in the Status bar (optional)
CONF_DASHBOARDS = "dashboards"  # option: [{name, layout, tiles}], Home first, up to 8
CONF_NAME = "name"
CONF_TILES = "tiles"  # option: entity per Tile, in Tile order (None = not set)

ROOM_PLACEHOLDER = "Home"  # until room detection exists
DEFAULT_PANEL_NAME = "esp-touch-panel"
HOME_NAME = "Home"  # name of the Home dashboard, always the first Dashboard
