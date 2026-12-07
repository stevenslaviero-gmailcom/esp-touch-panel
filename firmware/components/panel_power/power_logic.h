// Screen power logic (ticket 11): when the screen dims and sleeps, how bright each state is, and what
// counts as the top-edge swipe that opens Quick settings. No ESPHome or LVGL dependencies, so it is unit
// tested on a computer (tests/firmware).
#pragma once

#include <cstdint>

namespace esphome {
namespace panel_power {

enum class PowerState { AWAKE, DIM, ASLEEP };

constexpr uint32_t kDimAfterMs = 30 * 1000;
constexpr uint32_t kSleepAfterMs = 120 * 1000;

// Quick settings brightness slider range (percent). The slider can never turn the screen off, so the
// Panel cannot be left looking dead with no way to see the Sleep button.
constexpr int kMinPercent = 5;
// A dimmed screen is a quarter of the chosen brightness, but never so low that it looks off.
constexpr int kMinDimRaw = 8;

// Time since the last touch decides the state. Uses unsigned subtraction so the 32-bit millisecond
// counter wrapping (about every 49 days) does not matter.
class PowerTracker {
 public:
  explicit PowerTracker(uint32_t now_ms) : last_activity_(now_ms) {}

  PowerState state() const { return state_; }

  // A touch or key press, or a pickup. Returns true when it changed the state (the screen was dim or asleep).
  bool activity(uint32_t now_ms) {
    last_activity_ = now_ms;
    return set_(PowerState::AWAKE);
  }

  // Call regularly. Returns true when the state changed.
  bool tick(uint32_t now_ms) {
    uint32_t idle = now_ms - last_activity_;
    if (idle >= kSleepAfterMs) return set_(PowerState::ASLEEP);
    if (idle >= kDimAfterMs && state_ == PowerState::AWAKE) return set_(PowerState::DIM);
    return false;
  }

  // The Sleep button. Returns true when the Panel was not already asleep.
  bool sleep_now(uint32_t now_ms) {
    last_activity_ = now_ms - kSleepAfterMs;
    return set_(PowerState::ASLEEP);
  }

 private:
  bool set_(PowerState s) {
    if (s == state_) return false;
    state_ = s;
    return true;
  }
  PowerState state_{PowerState::AWAKE};
  uint32_t last_activity_;
};

inline int clamp_percent(int percent) {
  if (percent < kMinPercent) return kMinPercent;
  if (percent > 100) return 100;
  return percent;
}

// The display's brightness register (0 to 255) for a state, given the user's setting in percent.
inline int raw_brightness(PowerState state, int user_percent) {
  if (state == PowerState::ASLEEP) return 0;
  int awake = (clamp_percent(user_percent) * 255 + 50) / 100;
  if (state == PowerState::AWAKE) return awake;
  int dim = (awake + 2) / 4;
  if (dim < kMinDimRaw) dim = kMinDimRaw;
  return dim < awake ? dim : awake;
}

// Quick settings open on a swipe down that starts above the Tile grid (the Status bar and the gap under it,
// y < 48), travels 50 px or more, and is more vertical than sideways. Taps on Tiles, which start lower, and
// sideways Dashboard swipes are never this.
constexpr int kEdgeStartMaxY = 47;
constexpr int kEdgeSwipeMinTravel = 50;

inline bool is_top_edge_swipe(int x0, int y0, int x1, int y1) {
  int dx = x1 - x0, dy = y1 - y0;
  if (dx < 0) dx = -dx;
  return y0 <= kEdgeStartMaxY && dy >= kEdgeSwipeMinTravel && dy > dx;
}

}  // namespace panel_power
}  // namespace esphome
