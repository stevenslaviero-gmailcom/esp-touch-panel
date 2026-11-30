// Pure conversion from AXP2101 register values to battery percentage and charging state.
// No ESPHome or I2C dependencies, so it is unit tested on a computer (tests/firmware).
#pragma once

#include <cstdint>

namespace esphome {
namespace axp2101_battery {

// Raw values as read from the chip (register addresses in docs/hardware.md).
struct RawReading {
  uint8_t status1;       // 0x00: bit 5 VBUS good, bit 3 battery present
  uint8_t status2;       // 0x01: bits 7:5 charge state (1 charging, 2 discharging, 0 standby)
  int chip_percent;      // 0xA4 as read; 0xFF/-1 when the gauge has no value
  int voltage_mv;        // 0x34/0x35 ADC (14 bit), 0 when unreadable
};

struct BatteryState {
  bool present;          // a battery is connected
  bool usb_power;        // USB power is connected (the bolt)
  bool charging;         // actively charging
  int percent;           // 0-100, -1 when there is no battery
  bool from_curve;       // true when the voltage curve replaced the chip's percentage
};

// Single-cell Li-ion resting voltage (mV) to percent, linear between points.
// Approximate: good enough to catch a gauge that is clearly wrong.
inline int percent_from_voltage(int mv) {
  static const struct { int mv; int pct; } curve[] = {
      {3300, 0}, {3500, 5}, {3600, 15}, {3700, 35}, {3800, 55}, {3900, 70}, {4000, 82}, {4100, 92}, {4200, 100},
  };
  constexpr int n = sizeof(curve) / sizeof(curve[0]);
  if (mv <= curve[0].mv) return 0;
  if (mv >= curve[n - 1].mv) return 100;
  for (int i = 1; i < n; i++) {
    if (mv <= curve[i].mv) {
      int span = curve[i].mv - curve[i - 1].mv;
      return curve[i - 1].pct + (curve[i].pct - curve[i - 1].pct) * (mv - curve[i - 1].mv) / span;
    }
  }
  return 100;
}

// The chip's own percentage can misreport on this kind of board, so it is checked against the
// voltage curve. While discharging the two must agree within this many points. While charging the
// voltage is inflated by the charger, so the chip's value is only rejected when it is not a percentage at all.
constexpr int MAX_GAUGE_DISAGREEMENT = 25;

inline BatteryState convert(const RawReading &r) {
  BatteryState s{};
  s.present = (r.status1 & 0x08) != 0;
  s.usb_power = (r.status1 & 0x20) != 0;
  s.charging = s.present && ((r.status2 >> 5) & 0x07) == 1;
  if (!s.present) {
    s.percent = -1;
    return s;
  }
  bool chip_valid = r.chip_percent >= 0 && r.chip_percent <= 100;
  bool have_voltage = r.voltage_mv > 0;
  int curve = have_voltage ? percent_from_voltage(r.voltage_mv) : -1;
  bool use_curve = false;
  if (!chip_valid) {
    use_curve = have_voltage;
  } else if (have_voltage && !s.charging) {
    int diff = r.chip_percent - curve;
    if (diff < 0) diff = -diff;
    use_curve = diff > MAX_GAUGE_DISAGREEMENT;
  }
  if (use_curve) {
    s.percent = curve;
    s.from_curve = true;
  } else {
    s.percent = chip_valid ? r.chip_percent : 0;
  }
  return s;
}

}  // namespace axp2101_battery
}  // namespace esphome
