"""Constants for the ESP Touch Panel integration."""

DOMAIN = "esp_touch_panel"

CONF_PANEL_NAME = "panel_name"  # ESPHome node name of the Panel
CONF_ENTITY_ID = "entity_id"  # legacy (ticket 01): entity shown on Tile 1
CONF_LAYOUT = "layout"  # option: Layout preset name
CONF_WEATHER = "weather"  # option: weather entity shown in the Status bar (optional)
CONF_DASHBOARDS = "dashboards"  # option: [{name, layout, tiles}], Home first, up to 8
CONF_VOICE_LIST = "voice_list"  # option: to-do entity that answers to the spoken word "list" (optional)
CONF_TILE_OPTIONS = "tile_options"  # a Dashboard's per-Tile customisation, one entry (or None) per Tile position
CONF_NICKNAME = "nickname"  # a Tile's Nickname, inside its tile_options entry
CONF_COLOUR = "colour"  # a Tile's colour name (one of colours.COLOUR_NAMES), inside its tile_options entry
CONF_ICON = "icon"  # a Tile's chosen icon name (one of icons.ICON_NAMES), inside its tile_options entry
CONF_ROOM_ENTITY = "room_entity"  # option: sensor whose state is the Panel's detected Room (Bermuda's Area sensor)
CONF_ROOM = "room"  # a Dashboard's link: the id of the Home Assistant area it belongs to (not on Home)
CONF_NAME = "name"
CONF_TILES = "tiles"  # option: entity per Tile, in Tile order (None = not set)

ROOM_SWITCH_DELAY = 5  # seconds without touch before a change of Room switches the Dashboard
NO_ROOM_STATES = ("", "unknown", "unavailable", "not_home")  # a Room source state that means "no Room detected"
DEFAULT_PANEL_NAME = "esp-touch-panel"
HOME_NAME = "Home"  # name of the Home dashboard, always the first Dashboard

# The Timer tile (ticket 15) is not an entity: the countdowns come to the Panel from the voice pipeline. It sits in a
# Tile slot as this placeholder id, which no entity can have (the integration's own domain).
TIMER_TILE = f"{DOMAIN}.timers"
CONF_TIMER_TILE = "timer_tile"  # options-flow field: which Tile number is the Timer tile ("none" for no Tile)

VOICE_LIST_ALIAS = "list"  # the only Assist alias the integration adds (ADR 0007); never "shopping list"
