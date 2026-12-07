#pragma once

#include "esphome/core/component.h"
#include "esphome/core/hal.h"
#include "power_logic.h"

namespace esphome {
namespace panel_power {

// The state the YAML's lambdas read and change: the power state, and the brightness the owner chose.
class PanelPower : public Component {
 public:
  PanelPower() : tracker_(millis()) {}

  PowerState state() const { return this->tracker_.state(); }
  bool asleep() const { return this->state() == PowerState::ASLEEP; }
  // True when the call changed the state, so the caller applies it to the screen.
  bool activity() { return this->tracker_.activity(millis()); }
  bool tick() { return this->tracker_.tick(millis()); }
  bool sleep_now() { return this->tracker_.sleep_now(millis()); }

  int user_percent() const { return this->user_percent_; }
  void set_user_percent(int percent) { this->user_percent_ = clamp_percent(percent); }
  // The display's brightness register for the current state.
  int raw_brightness() const { return panel_power::raw_brightness(this->state(), this->user_percent_); }

 protected:
  PowerTracker tracker_;
  int user_percent_{100};
};

}  // namespace panel_power
}  // namespace esphome
