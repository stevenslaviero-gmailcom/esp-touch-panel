// Unit tests for the Timer tile text and the finished-timer alert (run by tests/firmware/test_timers.py).
#include <cstdio>
#include <string>
#include "timer_logic.h"

using namespace esphome::panel_timers;

static int failures = 0;
#define CHECK(cond) do { if (!(cond)) { printf("FAIL line %d: %s\n", __LINE__, #cond); failures++; } } while (0)

int main() {
  // Countdowns: minutes and seconds, hours from an hour up.
  CHECK(format_countdown(0) == "0:00");
  CHECK(format_countdown(59) == "0:59");
  CHECK(format_countdown(272) == "4:32");
  CHECK(format_countdown(3599) == "59:59");
  CHECK(format_countdown(3600) == "1:00:00");
  CHECK(format_countdown(3723) == "1:02:03");

  // No timers, one timer, an unnamed one.
  CHECK(tile_text({}) == "No timers");
  CHECK(tile_text({{"Pasta", 272, true}}) == "Pasta  4:32");
  CHECK(tile_text({{"", 60, true}}) == "Timer  1:00");

  // Several timers: soonest first, paused ones after the running ones and marked.
  CHECK(tile_text({{"Eggs", 600, true}, {"Pasta", 272, true}}) == "Pasta  4:32\nEggs  10:00");
  CHECK(tile_text({{"Paused", 10, false}, {"Eggs", 600, true}}) == "Eggs  10:00\nPaused  0:10 (paused)");

  // More than fit: three lines and a count of the rest.
  CHECK(tile_text({{"A", 1, true}, {"B", 2, true}, {"C", 3, true}, {"D", 4, true}, {"E", 5, true}}) ==
        "A  0:01\nB  0:02\nC  0:03\n+2 more");
  CHECK(tile_text({{"A", 1, true}, {"B", 2, true}, {"C", 3, true}}) == "A  0:01\nB  0:02\nC  0:03");

  // The alert: down until a timer finishes, then up until touched.
  { AlertTracker a;
    CHECK(!a.showing());
    CHECK(!a.chime_due(0));
    CHECK(!a.dismiss());
    CHECK(a.finished("Pasta", 1000));
    CHECK(a.showing());
    CHECK(a.title() == "Pasta");
    CHECK(a.more() == "");
    CHECK(a.dismiss());
    CHECK(!a.showing()); }
  // Several finish before a touch: one alert, the first name and a count; one touch clears all.
  { AlertTracker a;
    a.finished("Pasta", 0); a.finished("", 5); a.finished("Eggs", 9);
    CHECK(a.title() == "Pasta");
    CHECK(a.more() == "+2 more");
    CHECK(a.dismiss());
    CHECK(!a.showing()); }
  // Chimes: at once, then every 4 s, none after a touch, a fresh alert chimes at once again.
  { AlertTracker a;
    a.finished("Pasta", 1000);
    CHECK(a.chime_due(1000));
    CHECK(!a.chime_due(1001));
    CHECK(!a.chime_due(4999));
    CHECK(a.chime_due(5000));
    a.dismiss();
    CHECK(!a.chime_due(9000));
    a.finished("Eggs", 20000);
    CHECK(a.chime_due(20000)); }
  // The chime gives up after a couple of minutes but the alert stays up.
  { AlertTracker a;
    a.finished("Pasta", 0);
    uint32_t chimes = 0;
    for (uint32_t t = 0; t < 600000; t += 1000) if (a.chime_due(t)) chimes++;
    CHECK(chimes == kMaxChimes);
    CHECK(a.showing()); }
  // The millisecond clock wrapping round does not stop the chime.
  { AlertTracker a;
    a.finished("Pasta", 0xFFFFFFF0u);
    CHECK(a.chime_due(0xFFFFFFF0u));
    CHECK(!a.chime_due(0xFFFFFFF8u));
    CHECK(!a.chime_due(3983));
    CHECK(a.chime_due(3984)); }

  if (failures) { printf("%d failure(s)\n", failures); return 1; }
  printf("all timer tests passed\n");
  return 0;
}
