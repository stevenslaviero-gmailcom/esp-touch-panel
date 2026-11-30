// Unit tests for the battery conversion (run by tests/firmware/test_battery.py).
#include <cstdio>
#include "battery.h"

using namespace esphome::axp2101_battery;

static int failures = 0;
#define CHECK(cond) do { if (!(cond)) { printf("FAIL line %d: %s\n", __LINE__, #cond); failures++; } } while (0)

// status1: 0x08 battery present, 0x20 VBUS good. status2: charge state in bits 7:5.
constexpr uint8_t PRESENT = 0x08, VBUS = 0x20, CHARGING = 1 << 5, DISCHARGING = 2 << 5, STANDBY = 0;

int main() {
  // Discharging, chip and voltage agree: chip value is used.
  { auto s = convert({PRESENT, DISCHARGING, 70, 3900});
    CHECK(s.present && !s.charging && !s.usb_power && s.percent == 70 && !s.from_curve); }
  // Charging on USB: bolt and charging set.
  { auto s = convert({(uint8_t)(PRESENT | VBUS), CHARGING, 50, 3950});
    CHECK(s.present && s.charging && s.usb_power && s.percent == 50); }
  // Plugged in and full: USB power but not charging.
  { auto s = convert({(uint8_t)(PRESENT | VBUS), STANDBY, 100, 4200});
    CHECK(s.usb_power && !s.charging && s.percent == 100); }
  // No battery: percent -1, never charging even if the state bits say so.
  { auto s = convert({VBUS, CHARGING, 0, 0});
    CHECK(!s.present && !s.charging && s.usb_power && s.percent == -1); }
  // Chip has no value (0xFF read as 255, or -1): fall back to the curve.
  { auto s = convert({PRESENT, DISCHARGING, 255, 3700});
    CHECK(s.percent == 35 && s.from_curve); }
  { auto s = convert({PRESENT, DISCHARGING, -1, 3700});
    CHECK(s.percent == 35 && s.from_curve); }
  // Chip misreports while discharging (says 90, voltage says ~15): curve wins.
  { auto s = convert({PRESENT, DISCHARGING, 90, 3600});
    CHECK(s.percent == 15 && s.from_curve); }
  // Small disagreement is trusted to the chip.
  { auto s = convert({PRESENT, DISCHARGING, 40, 3700});
    CHECK(s.percent == 40 && !s.from_curve); }
  // While charging, inflated voltage must not override a valid chip percentage.
  { auto s = convert({(uint8_t)(PRESENT | VBUS), CHARGING, 30, 4150});
    CHECK(s.percent == 30 && !s.from_curve); }
  // No chip value and no voltage: 0, not garbage.
  { auto s = convert({PRESENT, DISCHARGING, -1, 0});
    CHECK(s.percent == 0 && !s.from_curve); }
  // Curve: endpoints, clamping and interpolation.
  CHECK(percent_from_voltage(3000) == 0);
  CHECK(percent_from_voltage(3300) == 0);
  CHECK(percent_from_voltage(3650) == 25);
  CHECK(percent_from_voltage(4200) == 100);
  CHECK(percent_from_voltage(4500) == 100);
  // Low battery just under the 15% red threshold.
  { auto s = convert({PRESENT, DISCHARGING, 14, 3590});
    CHECK(s.percent == 14); }

  if (failures == 0) printf("all passed\n");
  return failures ? 1 : 0;
}
