// Unit tests for the Listening screen logic (run by tests/firmware/test_voice.py).
#include <cstdio>
#include <string>
#include "voice_logic.h"

using namespace esphome::panel_voice;

static int failures = 0;
#define CHECK(cond) do { if (!(cond)) { printf("FAIL line %d: %s\n", __LINE__, #cond); failures++; } } while (0)

int main() {
  // Starts idle: the Dashboard shows.
  { VoiceTracker v;
    CHECK(v.stage() == Stage::IDLE);
    CHECK(!v.showing()); }
  // A normal request walks listening, thinking, speaking, and the screen stays up for 2 s after the reply ends.
  { VoiceTracker v;
    CHECK(v.start(1000));
    CHECK(v.stage() == Stage::LISTENING);
    CHECK(v.showing());
    CHECK(v.thinking(2000));
    CHECK(v.stage() == Stage::THINKING);
    CHECK(v.speaking(3000));
    CHECK(v.stage() == Stage::SPEAKING);
    CHECK(!v.tick(60000));                 // still speaking: no timeout while the reply plays
    CHECK(v.stage() == Stage::SPEAKING);
    v.reply_ended(10000);
    CHECK(v.showing());
    CHECK(!v.tick(11999));
    CHECK(v.showing());
    CHECK(v.tick(12000));                  // 2 s after the reply ended
    CHECK(v.stage() == Stage::IDLE);
    CHECK(!v.tick(13000)); }
  // A request with no spoken reply (for example no TTS) ends from the thinking stage and also returns after 2 s.
  { VoiceTracker v;
    v.start(0); v.thinking(100);
    v.reply_ended(200);
    CHECK(!v.tick(2199));
    CHECK(v.tick(2200));
    CHECK(v.stage() == Stage::IDLE); }
  // A tap cancels from any stage, at once, and says so (the caller stops the pipeline).
  { VoiceTracker v;
    v.start(0);
    CHECK(v.cancel());
    CHECK(v.stage() == Stage::IDLE);
    CHECK(!v.cancel());                    // nothing to cancel now
    v.start(10); v.thinking(20); v.speaking(30);
    CHECK(v.cancel());
    CHECK(v.stage() == Stage::IDLE); }
  // Late events from a cancelled request do not bring the screen back.
  { VoiceTracker v;
    v.start(0); v.cancel();
    CHECK(!v.thinking(10));
    CHECK(!v.speaking(20));
    CHECK(!v.error(30));
    CHECK(!v.reply_ended(40));
    CHECK(v.stage() == Stage::IDLE);
    CHECK(!v.tick(100000)); }
  // Home Assistant not responding shows the error icon, which then gives way to the Dashboard.
  { VoiceTracker v;
    v.start(0);
    CHECK(v.error(500));
    CHECK(v.stage() == Stage::ERROR);
    CHECK(!v.tick(500 + kErrorShowMs - 1));
    CHECK(v.tick(500 + kErrorShowMs));
    CHECK(v.stage() == Stage::IDLE); }
  // A press while the error icon is up starts a new request at once (found on the device: it was ignored for the
  // error's 3 s, so the key seemed not to work after "no text recognised").
  { VoiceTracker v;
    v.start(0);
    CHECK(v.error(500));
    CHECK(v.start(1000));
    CHECK(v.stage() == Stage::LISTENING);
    CHECK(!v.tick(500 + kErrorShowMs));   // the old error's timer is gone
    CHECK(v.stage() == Stage::LISTENING); }
  // An error can arrive from any stage, and a tap clears it at once.
  { VoiceTracker v;
    v.start(0); v.thinking(1);
    CHECK(v.error(2));
    CHECK(v.cancel());
    CHECK(v.stage() == Stage::IDLE); }
  // Starting again while a request is on screen does nothing (a second tap is a cancel, not a restart).
  { VoiceTracker v;
    CHECK(v.start(0));
    CHECK(!v.start(10));
    CHECK(v.stage() == Stage::LISTENING); }
  // A new request can start while the previous one is finishing its 2 s, and its own events then count.
  { VoiceTracker v;
    v.start(0); v.thinking(1); v.speaking(2); v.reply_ended(3);
    CHECK(v.start(500));
    CHECK(v.stage() == Stage::LISTENING);
    CHECK(!v.tick(2003));                  // the old 2 s timer must not close the new request
    CHECK(v.stage() == Stage::LISTENING); }
  // The listening stage times out if Home Assistant never answers, so the screen cannot stay up for ever.
  { VoiceTracker v;
    v.start(0); v.pipeline_listening();
    CHECK(!v.tick(kNoAnswerMs - 1));
    CHECK(v.tick(kNoAnswerMs));
    CHECK(v.stage() == Stage::ERROR); }
  { VoiceTracker v;
    v.start(0); v.thinking(1000);
    CHECK(!v.tick(1000 + kNoAnswerMs - 1));
    CHECK(v.tick(1000 + kNoAnswerMs));
    CHECK(v.stage() == Stage::ERROR); }
  // Home Assistant accepts the connection but never starts the pipeline (for example the device is disabled there):
  // no "listening" event within kNoStartMs is the error, long before the 30 s no-answer limit.
  { VoiceTracker v;
    v.start(0);
    CHECK(!v.tick(kNoStartMs - 1));
    CHECK(v.tick(kNoStartMs));
    CHECK(v.stage() == Stage::ERROR); }
  { VoiceTracker v;                        // the pipeline reported it is listening: no early error
    v.start(0);
    v.pipeline_listening();
    CHECK(!v.tick(kNoStartMs));
    CHECK(v.stage() == Stage::LISTENING);
    CHECK(!v.tick(kNoAnswerMs - 1));
    CHECK(v.tick(kNoAnswerMs)); }
  { VoiceTracker v;                        // a pipeline that skips straight to thinking counts as started
    v.start(0); v.thinking(1000);
    CHECK(!v.tick(1000 + kNoStartMs)); }
  { VoiceTracker v;                        // a new request starts un-acknowledged again
    v.start(0); v.pipeline_listening(); v.cancel(); v.start(100);
    CHECK(v.tick(100 + kNoStartMs)); }
  // Mic mute: voice does not start, and muting while a request is on screen ends it.
  { VoiceTracker v;
    v.set_muted(true);
    CHECK(v.muted());
    CHECK(!v.start(0));
    CHECK(v.stage() == Stage::IDLE);
    v.set_muted(false);
    CHECK(v.start(10));
    CHECK(v.set_muted(true));              // true: it ended a request in progress
    CHECK(v.stage() == Stage::IDLE);
    CHECK(!v.set_muted(true)); }
  // The 32-bit millisecond counter wrapping does not matter.
  { VoiceTracker v;
    v.start(0xFFFFFF00u); v.thinking(0xFFFFFF10u); v.speaking(0xFFFFFF20u);
    v.reply_ended(0xFFFFFFF0u);
    CHECK(!v.tick(0x000007BFu));           // 1999 ms after
    CHECK(v.tick(0x000007C0u));            // 2000 ms after, past the wrap
    CHECK(v.stage() == Stage::IDLE); }
  // Events only move forward: a late "thinking" after speaking, or any event after an error or after the reply
  // has ended, changes nothing.
  { VoiceTracker v;
    v.start(0); v.thinking(1); v.speaking(2);
    CHECK(!v.thinking(3));
    CHECK(v.stage() == Stage::SPEAKING); }
  { VoiceTracker v;
    v.start(0); v.error(1);
    CHECK(!v.speaking(2));
    CHECK(!v.thinking(2));
    CHECK(!v.error(3));                    // does not restart the error's timer
    CHECK(v.tick(1 + kErrorShowMs));
    CHECK(v.stage() == Stage::IDLE); }
  { VoiceTracker v;
    v.start(0); v.speaking(1); v.reply_ended(2);
    CHECK(!v.thinking(3));
    CHECK(!v.speaking(3));             // already shown speaking: a late repeat changes nothing
    CHECK(!v.reply_ended(1000));           // a second "ended" (the idle fallback) does not extend the 2 s
    CHECK(v.tick(2002));
    CHECK(v.stage() == Stage::IDLE); }
  // The pipeline's end can arrive just before the reply starts: the reply then holds the screen until it ends.
  { VoiceTracker v;
    v.start(0); v.thinking(1); v.reply_ended(2);
    CHECK(v.speaking(1000));
    CHECK(v.stage() == Stage::SPEAKING);
    CHECK(!v.tick(5000));
    CHECK(v.stage() == Stage::SPEAKING);
    v.reply_ended(6000);
    CHECK(v.tick(8000)); }
  // The pipeline can go straight from listening to speaking (no separate thinking event).
  { VoiceTracker v;
    v.start(0);
    CHECK(v.speaking(1));
    CHECK(v.stage() == Stage::SPEAKING); }
  // Wake word (ticket 14): listened for only while USB power is connected, the mic is not muted and no request is on
  // screen (the pipeline is using the microphone then).
  CHECK(wake_word_wanted(true, false, false));
  CHECK(!wake_word_wanted(false, false, false));   // on battery: off
  CHECK(!wake_word_wanted(true, true, false));     // muted: off
  CHECK(!wake_word_wanted(true, false, true));     // a request is on screen: paused
  CHECK(!wake_word_wanted(false, true, true));
  // The Status bar mic: mic while the wake word listens, mic-off (grey) on battery, mic-off (red) when muted.
  CHECK(status_mic_icon(false, true) == MicIcon::MIC);
  CHECK(status_mic_icon(false, false) == MicIcon::MIC_OFF);
  CHECK(status_mic_icon(true, true) == MicIcon::MIC_OFF_MUTED);
  CHECK(status_mic_icon(true, false) == MicIcon::MIC_OFF_MUTED);
  // The wake word dropdown: the stock models, "okay nabu" first and the default; anything unknown falls back to it.
  CHECK(kWakeWordCount == 4);
  CHECK(std::string(kWakeWords[0]) == "okay nabu");
  CHECK(wake_word_index("okay nabu") == 0);
  CHECK(wake_word_index("hey jarvis") == 1);
  CHECK(wake_word_index("hey mycroft") == 2);
  CHECK(wake_word_index("alexa") == 3);
  CHECK(wake_word_index("") == 0);
  CHECK(wake_word_index("computer") == 0);

  if (failures) { printf("%d failure(s)\n", failures); return 1; }
  printf("ok\n");
  return 0;
}
