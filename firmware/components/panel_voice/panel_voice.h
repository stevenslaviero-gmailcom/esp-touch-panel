#pragma once

#include "esphome/core/component.h"
#include "esphome/core/hal.h"
#include "voice_logic.h"

namespace esphome {
namespace panel_voice {

// The state the YAML's lambdas read and change: which stage the Listening screen shows, and mic mute.
class PanelVoice : public Component {
 public:
  Stage stage() const { return this->tracker_.stage(); }
  bool showing() const { return this->tracker_.showing(); }
  bool muted() const { return this->tracker_.muted(); }
  // Each returns true when the screen needs redrawing.
  bool start() { return this->tracker_.start(millis()); }
  void pipeline_listening() { this->tracker_.pipeline_listening(); }
  bool thinking() { return this->tracker_.thinking(millis()); }
  bool speaking() { return this->tracker_.speaking(millis()); }
  bool error() { return this->tracker_.error(millis()); }
  bool reply_ended() { return this->tracker_.reply_ended(millis()); }
  bool cancel() { return this->tracker_.cancel(); }
  bool tick() { return this->tracker_.tick(millis()); }
  bool set_muted(bool muted) { return this->tracker_.set_muted(muted); }

  bool status_mic_on() const { return panel_voice::status_mic_on(this->muted()); }

 protected:
  VoiceTracker tracker_;
};

}  // namespace panel_voice
}  // namespace esphome
