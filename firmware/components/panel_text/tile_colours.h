// The 16 named Tile colours (ticket 31): each is {name, fill, text}, the text colour being the one readable on the fill.
// Kept in step with custom_components/esp_touch_panel/colours.py, the one definition; tests/test_tile_colour.py checks
// the two are the same. The integration sends a colour by name; the Panel looks it up here and draws what it is told.
// No ESPHome or LVGL dependencies, so it is unit tested on a computer (tests/firmware).
#pragma once

#include <cstdint>
#include <cstring>

namespace esphome {
namespace panel_text {

struct TileColour {
  const char *name;
  uint32_t fill;
  uint32_t text;
};

static const TileColour TILE_COLOURS[] = {
    {"red", 0xC62828, 0xFFFFFF},     {"orange", 0xEF6C00, 0x15181C}, {"yellow", 0xFDD835, 0x15181C},
    {"lime", 0xAFB42B, 0x15181C},    {"green", 0x2E7D32, 0xFFFFFF},  {"mint", 0x80CBC4, 0x15181C},
    {"teal", 0x00796B, 0xFFFFFF},    {"cyan", 0x00ACC1, 0x15181C},   {"sky", 0x4FC3F7, 0x15181C},
    {"blue", 0x1565C0, 0xFFFFFF},    {"indigo", 0x3949AB, 0xFFFFFF}, {"purple", 0x7B1FA2, 0xFFFFFF},
    {"pink", 0xF48FB1, 0x15181C},    {"magenta", 0xAD1457, 0xFFFFFF}, {"brown", 0x6D4C41, 0xFFFFFF},
    {"white", 0xF5F5F5, 0x15181C},
};

// The colour called `name`, or nullptr for "" and any name not in the table (the Tile then looks as it did before).
inline const TileColour *find_tile_colour(const char *name) {
  for (const TileColour &c : TILE_COLOURS)
    if (std::strcmp(c.name, name) == 0) return &c;
  return nullptr;
}

}  // namespace panel_text
}  // namespace esphome
