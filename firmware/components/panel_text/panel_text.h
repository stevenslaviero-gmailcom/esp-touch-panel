#pragma once

#include "esphome/core/component.h"
#include "text_logic.h"
#include "tile_colours.h"

namespace esphome {
namespace panel_text {

// Holds nothing: the YAML's lambdas call panel_text::drawable() (text_logic.h) and panel_text::find_tile_colour() (tile_colours.h), unit tested.
class PanelText : public Component {};

}  // namespace panel_text
}  // namespace esphome
