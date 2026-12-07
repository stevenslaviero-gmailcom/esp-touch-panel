// Unit tests for the screen power logic (run by tests/firmware/test_power.py).
#include <cstdio>
#include "power_logic.h"

using namespace esphome::panel_power;

static int failures = 0;
#define CHECK(cond) do { if (!(cond)) { printf("FAIL line %d: %s\n", __LINE__, #cond); failures++; } } while (0)

int main() {
  // Starts awake, and stays awake before 30 s of no touch.
  { PowerTracker t(0);
    CHECK(t.state() == PowerState::AWAKE);
    CHECK(!t.tick(29999));
    CHECK(t.state() == PowerState::AWAKE); }
  // Dims at 30 s, sleeps at 2 minutes.
  { PowerTracker t(0);
    CHECK(t.tick(30000));
    CHECK(t.state() == PowerState::DIM);
    CHECK(!t.tick(119999));
    CHECK(t.state() == PowerState::DIM);
    CHECK(t.tick(120000));
    CHECK(t.state() == PowerState::ASLEEP);
    CHECK(!t.tick(500000)); }
  // A touch restarts the countdown, and wakes from dim and from sleep (reporting the change).
  { PowerTracker t(0);
    CHECK(!t.activity(20000));            // already awake: no change
    CHECK(!t.tick(49999));
    CHECK(t.tick(50000));                 // 30 s after the touch, not after boot
    CHECK(t.activity(60000));             // woke from dim
    CHECK(t.state() == PowerState::AWAKE);
    t.tick(200000);
    CHECK(t.state() == PowerState::ASLEEP);
    CHECK(t.activity(200001));            // woke from sleep
    CHECK(t.state() == PowerState::AWAKE); }
  // The sleep button sleeps at once; a touch after that wakes.
  { PowerTracker t(0);
    CHECK(t.sleep_now(1000));
    CHECK(t.state() == PowerState::ASLEEP);
    CHECK(!t.sleep_now(1001));            // already asleep
    CHECK(t.activity(2000));
    CHECK(t.state() == PowerState::AWAKE); }
  // The millisecond counter wraps after about 49 days: the countdown still works across it.
  { PowerTracker t(0xFFFFFF00u);
    CHECK(!t.tick(100));
    CHECK(t.tick(30000 - 256 + 0xFFu));   // 30 s after 0xFFFFFF00, past the wrap
    CHECK(t.state() == PowerState::DIM); }
  // Brightness: user setting 100% is full, dim is a quarter of it (never fully off), asleep is off.
  CHECK(raw_brightness(PowerState::AWAKE, 100) == 255);
  CHECK(raw_brightness(PowerState::AWAKE, 50) == 128);
  CHECK(raw_brightness(PowerState::DIM, 100) == 64);
  CHECK(raw_brightness(PowerState::DIM, 5) >= kMinDimRaw);
  CHECK(raw_brightness(PowerState::ASLEEP, 100) == 0);
  // The user's setting is kept within the slider's range.
  CHECK(clamp_percent(0) == kMinPercent);
  CHECK(clamp_percent(500) == 100);
  CHECK(clamp_percent(60) == 60);
  CHECK(raw_brightness(PowerState::AWAKE, 0) > 0);  // the slider can never turn the screen off
  // Top-edge swipe: starts above the Tile grid (y < 48), travels down 50 px or more, mostly vertical.
  CHECK(is_top_edge_swipe(240, 10, 245, 120));
  CHECK(is_top_edge_swipe(240, 47, 240, 97));
  CHECK(!is_top_edge_swipe(240, 48, 240, 200));   // starts on the Tile grid
  CHECK(!is_top_edge_swipe(240, 10, 240, 40));    // too short: a tap or a nudge on the Status bar
  CHECK(!is_top_edge_swipe(240, 10, 400, 80));    // mostly sideways: a Dashboard swipe
  CHECK(!is_top_edge_swipe(240, 100, 240, 10));   // upward
  // Tile taps are not edge swipes.
  CHECK(!is_top_edge_swipe(100, 100, 100, 102));
  if (failures == 0) printf("all power tests passed\n");
  return failures == 0 ? 0 : 1;
}
