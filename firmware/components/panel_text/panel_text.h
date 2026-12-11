#pragma once

#include "esphome/core/component.h"
#include "text_logic.h"

namespace esphome {
namespace panel_text {

// Holds nothing: the YAML's lambdas call panel_text::drawable() (text_logic.h, unit tested).
class PanelText : public Component {};

}  // namespace panel_text
}  // namespace esphome
