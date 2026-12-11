// Text the Panel's font can draw (ticket 30). The Tile and Detail view fonts are LVGL's built-in Montserrat, which has
// the ASCII characters and the degree sign but no accented letters or emoji; LVGL would leave such a character blank.
// A name the owner types (a Nickname) can hold any character, so each one the font lacks is shown as "?".
// No ESPHome or LVGL dependencies, so it is unit tested on a computer (tests/firmware).
#pragma once

#include <string>

namespace esphome {
namespace panel_text {

// `text` with every non-ASCII character except the degree sign replaced by a single "?".
inline std::string drawable(const std::string &text) {
  std::string out;
  size_t i = 0;
  while (i < text.size()) {
    unsigned char c = static_cast<unsigned char>(text[i]);
    if (c < 0x80) {
      out += static_cast<char>(c);
      i++;
      continue;
    }
    // Length of the UTF-8 sequence this byte starts (a stray continuation byte counts as one).
    size_t len = c >= 0xF0 ? 4 : c >= 0xE0 ? 3 : c >= 0xC0 ? 2 : 1;
    if (len == 2 && c == 0xC2 && i + 1 < text.size() && static_cast<unsigned char>(text[i + 1]) == 0xB0) {
      out += "\xC2\xB0";  // the degree sign
      i += 2;
      continue;
    }
    out += '?';
    i++;
    // Skip the rest of the character: its continuation bytes (10xxxxxx), at most len - 1 of them.
    for (size_t k = 1; k < len && i < text.size() && (static_cast<unsigned char>(text[i]) & 0xC0) == 0x80; k++) i++;
  }
  return out;
}

}  // namespace panel_text
}  // namespace esphome
