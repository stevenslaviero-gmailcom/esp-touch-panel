// The curated Tile icons (ticket 32): each is {name, glyph}, the glyph being the Material Design Icons character
// (webfont v7.4.47) as UTF-8. Kept in step with custom_components/esp_touch_panel/icons.py, the one definition, and with
// the glyphs of the `mdi_tile` font in esp_touch_panel.yaml; tests/test_tile_icon.py checks all three agree. The
// integration sends an icon by name (already resolved: chosen, the entity's own, or its kind's); the Panel looks it up
// here and draws what it is told. No ESPHome or LVGL dependencies, so it is unit tested on a computer (tests/firmware).
#pragma once

#include <cstring>

namespace esphome {
namespace panel_text {

struct TileIcon {
  const char *name;
  const char *glyph;
};

static const TileIcon TILE_ICONS[] = {
    {"lightbulb", "\U000F0335"},
    {"lightbulb-outline", "\U000F0336"},
    {"ceiling-light", "\U000F0769"},
    {"lamp", "\U000F06B5"},
    {"floor-lamp", "\U000F08DD"},
    {"toggle-switch", "\U000F0521"},
    {"power-plug", "\U000F06A5"},
    {"flash", "\U000F0241"},
    {"fan", "\U000F0210"},
    {"thermostat", "\U000F0393"},
    {"thermometer", "\U000F050F"},
    {"radiator", "\U000F0438"},
    {"air-conditioner", "\U000F001B"},
    {"water-percent", "\U000F058E"},
    {"gauge", "\U000F029A"},
    {"speaker", "\U000F04C3"},
    {"music", "\U000F075A"},
    {"television", "\U000F0502"},
    {"laptop", "\U000F0322"},
    {"weather-partly-cloudy", "\U000F0595"},
    {"eye", "\U000F0208"},
    {"palette-outline", "\U000F0E0C"},
    {"script-text", "\U000F0BC2"},
    {"timer-outline", "\U000F051B"},
    {"format-list-checks", "\U000F0756"},
    {"home-outline", "\U000F06A1"},
    {"sofa-outline", "\U000F156D"},
    {"bed-outline", "\U000F0099"},
    {"silverware-fork-knife", "\U000F0A70"},
    {"shower", "\U000F09A0"},
    {"door-closed", "\U000F081B"},
    {"garage", "\U000F06D9"},
    {"lock", "\U000F033E"},
    {"window-closed-variant", "\U000F11DB"},
    {"blinds", "\U000F00AC"},
    {"flower-outline", "\U000F09F0"},
    {"washing-machine", "\U000F072A"},
    {"robot-vacuum", "\U000F070D"},
    {"coffee-maker", "\U000F109F"},
};

// The glyph of the icon called `name`, or "" for "" and any name not in the table (the Tile then shows no icon).
inline const char *find_tile_icon(const char *name) {
  for (const TileIcon &i : TILE_ICONS)
    if (std::strcmp(i.name, name) == 0) return i.glyph;
  return "";
}

}  // namespace panel_text
}  // namespace esphome
