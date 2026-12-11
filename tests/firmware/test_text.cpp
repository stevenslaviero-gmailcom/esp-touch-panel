// Unit tests for the Tile and Detail view names the Panel's font can draw (run by tests/firmware/test_text.py).
#include <cstdio>
#include <cstring>
#include <string>
#include "text_logic.h"
#include "tile_colours.h"
#include "tile_icons.h"

using namespace esphome::panel_text;

static int failures = 0;
#define CHECK(cond) do { if (!(cond)) { printf("FAIL line %d: %s\n", __LINE__, #cond); failures++; } } while (0)

int main() {
  // Plain ASCII is drawn as it is.
  CHECK(drawable("Ceiling") == "Ceiling");
  CHECK(drawable("Tom's") == "Tom's");
  CHECK(drawable("") == "");
  // The degree sign is in the font (weather values use it).
  CHECK(drawable("Sunny 21\xC2\xB0") == "Sunny 21\xC2\xB0");
  // A character the font has no glyph for (two, three and four bytes in UTF-8) becomes one "?", not a blank.
  CHECK(drawable("Caf\xC3\xA9") == "Caf?");
  CHECK(drawable("\xE6\x97\xA5\xE6\x9C\xAC") == "??");
  CHECK(drawable("A\xF0\x9F\x92\xA1" "B") == "A?B");
  // Newlines stay (the Tile puts the value under the label).
  CHECK(drawable("a\nb") == "a\nb");
  // Broken UTF-8 never leaves a blank or runs past the end.
  CHECK(drawable("ab\xC3") == "ab?");
  CHECK(drawable("\x80z") == "?z");

  // Tile colours (ticket 31): found by name; "" and unknown names are not colours.
  CHECK(find_tile_colour("blue") != nullptr && find_tile_colour("blue")->fill == 0x1565C0);
  CHECK(find_tile_colour("yellow")->text == 0x15181C);  // dark text on a light colour
  CHECK(find_tile_colour("") == nullptr);
  CHECK(find_tile_colour("chartreuse") == nullptr);
  CHECK(find_tile_colour("Blue") == nullptr);

  // Tile icons (ticket 32): found by name, as the UTF-8 of their Material Design Icons character; "" and unknown names draw nothing.
  CHECK(std::strcmp(find_tile_icon("lightbulb"), "\xF3\xB0\x8C\xB5") == 0);  // U+F0335
  CHECK(std::strcmp(find_tile_icon(""), "") == 0);
  CHECK(std::strcmp(find_tile_icon("rocket-launch"), "") == 0);
  CHECK(std::strcmp(find_tile_icon("Lightbulb"), "") == 0);

  if (failures) { printf("%d failure(s)\n", failures); return 1; }
  printf("all text tests passed\n");
  return 0;
}
