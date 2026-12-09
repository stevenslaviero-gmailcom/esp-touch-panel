// Timer tile and alert logic (ticket 15): the Tile's countdown text, and the full-screen alert that a finished timer
// raises until touched. No ESPHome or LVGL dependencies, so it is unit tested on a computer (tests/firmware).
#pragma once

#include <algorithm>
#include <cstdint>
#include <string>
#include <vector>

namespace esphome {
namespace panel_timers {

// One running or paused timer, as the voice assistant reports it.
struct TimerEntry {
  std::string name;
  uint32_t seconds_left;
  bool active;
};

// Lines the Timer tile has room for; more timers show as "+N more".
constexpr size_t kMaxLines = 3;
// The alert chimes again this often until it is touched, and gives up chiming (the alert stays) after this many.
constexpr uint32_t kChimeEveryMs = 4000;
constexpr uint32_t kMaxChimes = 30;

// "4:32", or "1:02:03" from an hour up.
inline std::string format_countdown(uint32_t seconds) {
  char buf[16];
  if (seconds >= 3600) {
    snprintf(buf, sizeof buf, "%u:%02u:%02u", (unsigned) (seconds / 3600), (unsigned) (seconds / 60 % 60),
             (unsigned) (seconds % 60));
  } else {
    snprintf(buf, sizeof buf, "%u:%02u", (unsigned) (seconds / 60), (unsigned) (seconds % 60));
  }
  return buf;
}

// Timers without a name are just "Timer".
inline std::string display_name(const std::string &name) { return name.empty() ? "Timer" : name; }

// The Tile's lines under its label: soonest timer first (paused ones last), "Name  4:32", "(paused)" after a paused
// countdown, then "+N more" if they do not all fit. "No timers" when there are none.
inline std::string tile_text(std::vector<TimerEntry> timers) {
  if (timers.empty()) return "No timers";
  std::stable_sort(timers.begin(), timers.end(), [](const TimerEntry &a, const TimerEntry &b) {
    if (a.active != b.active) return a.active;
    return a.seconds_left < b.seconds_left;
  });
  std::string text;
  size_t shown = std::min(timers.size(), kMaxLines);
  for (size_t i = 0; i < shown; i++) {
    if (i) text += "\n";
    text += display_name(timers[i].name) + "  " + format_countdown(timers[i].seconds_left);
    if (!timers[i].active) text += " (paused)";
  }
  if (timers.size() > shown) text += "\n+" + std::to_string(timers.size() - shown) + " more";
  return text;
}

// The finished-timer alert: up while any finished timer is untouched, with a chime now and then.
class AlertTracker {
 public:
  bool showing() const { return !names_.empty(); }
  // A timer has finished. Returns true when the alert screen needs redrawing.
  bool finished(const std::string &name, uint32_t now_ms) {
    if (names_.empty()) {
      chimes_ = 0;
      next_chime_ms_ = now_ms;
    }
    names_.push_back(display_name(name));
    return true;
  }
  // A touch on the alert: it goes away, whatever number of timers finished. Returns true when it was showing.
  bool dismiss() {
    bool was = showing();
    names_.clear();
    return was;
  }
  // What the alert says: the first finished timer's name, and "+N more" when several finished untouched.
  std::string title() const { return names_.empty() ? "" : names_.front(); }
  std::string more() const {
    return names_.size() > 1 ? "+" + std::to_string(names_.size() - 1) + " more" : "";
  }
  // True when the chime should play now: at once, then every kChimeEveryMs, up to kMaxChimes times.
  bool chime_due(uint32_t now_ms) {
    if (!showing() || chimes_ >= kMaxChimes) return false;
    if ((int32_t) (now_ms - next_chime_ms_) < 0) return false;
    chimes_++;
    next_chime_ms_ = now_ms + kChimeEveryMs;
    return true;
  }

 protected:
  std::vector<std::string> names_;
  uint32_t chimes_{0};
  uint32_t next_chime_ms_{0};
};

}  // namespace panel_timers
}  // namespace esphome
