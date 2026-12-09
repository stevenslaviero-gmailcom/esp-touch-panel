#pragma once

#include "esphome/core/component.h"
#include "esphome/core/hal.h"
#include "timer_logic.h"

namespace esphome {
namespace panel_timers {

// The state the YAML's lambdas read and change: which finished timers the alert shows.
class PanelTimers : public Component {
 public:
  bool alert_showing() const { return this->alert_.showing(); }
  bool timer_finished(const std::string &name) { return this->alert_.finished(name, millis()); }
  bool dismiss_alert() { return this->alert_.dismiss(); }
  std::string alert_title() const { return this->alert_.title(); }
  std::string alert_more() const { return this->alert_.more(); }
  bool chime_due() { return this->alert_.chime_due(millis()); }

 protected:
  AlertTracker alert_;
};

}  // namespace panel_timers
}  // namespace esphome
