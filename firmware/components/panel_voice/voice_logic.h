// Listening screen logic (ticket 13): which stage of a voice request the screen shows, when it gives way back to
// the Dashboard, what a tap does, and what mic mute does. No ESPHome or LVGL dependencies, so it is unit tested on
// a computer (tests/firmware).
#pragma once

#include <cstdint>
#include <cstring>

namespace esphome {
namespace panel_voice {

enum class Stage { IDLE, LISTENING, THINKING, SPEAKING, ERROR };

// The Listening screen stays up this long after the reply has finished (spec: about 2 seconds).
constexpr uint32_t kReturnAfterMs = 2000;
// How long the error icon shows before the Dashboard comes back.
constexpr uint32_t kErrorShowMs = 3000;
// Home Assistant not answering: listening or thinking for this long becomes the error icon, so the screen can never
// stay up for ever. Speaking has no limit: a long answer is allowed to finish.
constexpr uint32_t kNoAnswerMs = 30000;
// Home Assistant never reports that the pipeline is listening (it accepted the connection but ignores the request):
// the error icon comes after this long.
constexpr uint32_t kNoStartMs = 5000;

class VoiceTracker {
 public:
  Stage stage() const { return stage_; }
  // True while the Listening screen replaces the Dashboard.
  bool showing() const { return stage_ != Stage::IDLE; }
  bool muted() const { return muted_; }

  // A tap on the screen or the key press starts voice. Does nothing when the mic is muted or a request is already
  // on screen (one that has finished and is only waiting out its 2 s, or that is showing the error icon, does not count: a new request replaces it).
  // Returns true when the Listening screen should appear.
  bool start(uint32_t now_ms) {
    if (muted_ || (stage_ != Stage::IDLE && !ending_ && stage_ != Stage::ERROR)) return false;
    return enter_(Stage::LISTENING, now_ms);
  }

  // The pipeline's progress. Events only move forward (listening, thinking, speaking), and an event for a request
  // that was cancelled, has failed or has finished is ignored, so a late event cannot bring the screen back or
  // push it backwards.
  bool thinking(uint32_t now_ms) {
    if (stage_ != Stage::LISTENING && stage_ != Stage::THINKING) return false;
    return progress_(Stage::THINKING, now_ms);
  }
  bool speaking(uint32_t now_ms) {
    if (stage_ != Stage::LISTENING && stage_ != Stage::THINKING && stage_ != Stage::SPEAKING) return false;
    // The pipeline can report its end just before the reply starts playing: a reply that has not been shown yet
    // cancels the pending return, so the screen stays up until the reply itself ends.
    if (ending_ && stage_ != Stage::SPEAKING) return enter_(Stage::SPEAKING, now_ms);
    return progress_(Stage::SPEAKING, now_ms);
  }
  bool error(uint32_t now_ms) {
    if (stage_ == Stage::ERROR) return false;
    return progress_(Stage::ERROR, now_ms);
  }

  // The reply has finished playing (or the pipeline ended): the Dashboard returns after kReturnAfterMs. An error
  // already on screen keeps its own, longer time, and a second call does not extend the 2 s.
  bool reply_ended(uint32_t now_ms) {
    if (stage_ == Stage::IDLE || stage_ == Stage::ERROR || ending_) return false;
    ending_ = true;
    since_ = now_ms;
    return true;
  }

  // The pipeline reported that it is listening: Home Assistant is answering.
  void pipeline_listening() { started_ = true; }

  // A tap on the Listening screen. Returns true when it cancelled a request, so the caller stops the pipeline.
  bool cancel() {
    if (stage_ == Stage::IDLE) return false;
    stage_ = Stage::IDLE;
    ending_ = false;
    return true;
  }

  // Call regularly. Returns true when the stage changed.
  bool tick(uint32_t now_ms) {
    uint32_t since = now_ms - since_;
    switch (stage_) {
      case Stage::IDLE:
        return false;
      case Stage::ERROR:
        if (since >= kErrorShowMs) return cancel();
        return false;
      case Stage::LISTENING:
      case Stage::THINKING:
        if (stage_ == Stage::LISTENING && !started_ && !ending_ && since >= kNoStartMs) {
          stage_ = Stage::ERROR;
          since_ = now_ms;
          return true;
        }
        if (!ending_ && since >= kNoAnswerMs) {
          stage_ = Stage::ERROR;
          since_ = now_ms;
          return true;
        }
        break;
      case Stage::SPEAKING:
        break;
    }
    if (ending_ && since >= kReturnAfterMs) return cancel();
    return false;
  }

  // Mic mute. Returns true when it ended a request that was on screen.
  bool set_muted(bool muted) {
    muted_ = muted;
    return muted ? cancel() : false;
  }

 private:
  bool enter_(Stage s, uint32_t now_ms) {
    // A new request starts un-acknowledged; any later stage means the pipeline is running.
    started_ = (s != Stage::LISTENING);
    stage_ = s;
    ending_ = false;
    since_ = now_ms;
    return true;
  }
  bool progress_(Stage s, uint32_t now_ms) {
    if (stage_ == Stage::IDLE || ending_) return false;
    return enter_(s, now_ms);
  }
  Stage stage_{Stage::IDLE};
  bool ending_{false};
  bool started_{false};
  bool muted_{false};
  uint32_t since_{0};
};

// The Status bar's mic icon (ticket 14): a mic while the wake word listens, a grey mic-off on battery (voice starts by
// touch or key), a red mic-off when muted.
enum class MicIcon { MIC, MIC_OFF, MIC_OFF_MUTED };
inline MicIcon status_mic_icon(bool muted, bool wake_listening) {
  if (muted) return MicIcon::MIC_OFF_MUTED;
  return wake_listening ? MicIcon::MIC : MicIcon::MIC_OFF;
}

// The wake word is listened for only while USB power is connected (saves the battery), the mic is not muted, and no
// request is on screen (the pipeline is using the microphone then; listening resumes when the screen goes).
inline bool wake_word_wanted(bool usb_power, bool muted, bool request_showing) {
  return usb_power && !muted && !request_showing;
}

// The stock open wake word models, as the dropdown in Home Assistant offers them. The first is the default. The
// order is the order of the models in the firmware's micro_wake_word block.
constexpr int kWakeWordCount = 4;
constexpr const char *kWakeWords[kWakeWordCount] = {"okay nabu", "hey jarvis", "hey mycroft", "alexa"};

// The model a dropdown option names; anything unknown (an option removed in a later version) is the default.
inline int wake_word_index(const char *option) {
  for (int i = 0; i < kWakeWordCount; i++)
    if (option != nullptr && std::strcmp(option, kWakeWords[i]) == 0) return i;
  return 0;
}

}  // namespace panel_voice
}  // namespace esphome
