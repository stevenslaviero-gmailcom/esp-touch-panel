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

  // The wake word (ticket 14): the USB power state is set from the battery's sensor; wake_wanted() says whether the
  // wake word should be listening now.
  bool usb_power() const { return this->usb_power_; }
  void set_usb_power(bool on) { this->usb_power_ = on; }
  bool wake_wanted() const { return wake_word_wanted(this->usb_power_, this->muted(), this->showing()); }
  // The wake word is on and listening (set from the YAML after it starts or stops).
  bool wake_listening() const { return this->wake_listening_; }
  void set_wake_listening(bool on) { this->wake_listening_ = on; }
  MicIcon mic_icon() const { return status_mic_icon(this->muted(), this->wake_listening_); }
  static int wake_word_index(const char *option) { return panel_voice::wake_word_index(option); }

 protected:
  VoiceTracker tracker_;
  bool usb_power_{false};
  bool wake_listening_{false};
};

}  // namespace panel_voice
}  // namespace esphome
