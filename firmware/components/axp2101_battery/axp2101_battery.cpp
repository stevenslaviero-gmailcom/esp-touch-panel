#include "axp2101_battery.h"
#include "battery.h"
#include "esphome/core/log.h"

namespace esphome {
namespace axp2101_battery {

static const char *const TAG = "axp2101_battery";

static const uint8_t REG_STATUS1 = 0x00;
static const uint8_t REG_STATUS2 = 0x01;
static const uint8_t REG_ADC_CHANNEL_CTRL = 0x30;  // bit 0: battery voltage ADC enable
static const uint8_t REG_VBAT_H = 0x34;
static const uint8_t REG_VBAT_L = 0x35;
static const uint8_t REG_BATTERY_PERCENT = 0xA4;

void AXP2101Battery::setup() {
  // Only the battery voltage ADC is switched on (needed for the voltage curve). No power rails are
  // touched: display and audio work on power-on defaults (docs/hardware.md).
  uint8_t ctrl;
  if (this->read_register(REG_ADC_CHANNEL_CTRL, &ctrl, 1) != i2c::ERROR_OK) {
    ESP_LOGE(TAG, "AXP2101 not responding at 0x%02X", this->address_);
    this->mark_failed();
    return;
  }
  ESP_LOGI(TAG, "ADC channel control was 0x%02X", ctrl);
  ctrl |= 0x01;
  this->write_register(REG_ADC_CHANNEL_CTRL, &ctrl, 1);
}

void AXP2101Battery::update() {
  uint8_t status1, status2, percent, vh, vl;
  if (this->read_register(REG_STATUS1, &status1, 1) != i2c::ERROR_OK ||
      this->read_register(REG_STATUS2, &status2, 1) != i2c::ERROR_OK ||
      this->read_register(REG_BATTERY_PERCENT, &percent, 1) != i2c::ERROR_OK ||
      this->read_register(REG_VBAT_H, &vh, 1) != i2c::ERROR_OK ||
      this->read_register(REG_VBAT_L, &vl, 1) != i2c::ERROR_OK) {
    ESP_LOGW(TAG, "Read failed");
    this->status_set_warning();
    return;
  }
  this->status_clear_warning();
  int mv = ((vh & 0x3F) << 8) | vl;
  // The chip reports 0xFF (or 0 with no battery) when it has no percentage.
  RawReading raw{status1, status2, percent == 0xFF ? -1 : (int) percent, mv};
  BatteryState s = convert(raw);
  ESP_LOGD(TAG, "raw status1=0x%02X status2=0x%02X chip_pct=%u vbat=%d mV -> present=%d usb=%d charging=%d pct=%d%s",
           status1, status2, percent, mv, s.present, s.usb_power, s.charging, s.percent,
           s.from_curve ? " (voltage curve)" : "");
  if (this->percentage_ != nullptr) {
    if (s.present) this->percentage_->publish_state(s.percent);
    else this->percentage_->publish_state(NAN);
  }
  if (this->voltage_ != nullptr) this->voltage_->publish_state(mv / 1000.0f);
  if (this->charging_ != nullptr) this->charging_->publish_state(s.charging);
  if (this->usb_power_ != nullptr) this->usb_power_->publish_state(s.usb_power);
}

void AXP2101Battery::dump_config() {
  ESP_LOGCONFIG(TAG, "AXP2101 battery:");
  LOG_I2C_DEVICE(this);
  LOG_UPDATE_INTERVAL(this);
  LOG_SENSOR("  ", "Percentage", this->percentage_);
  LOG_SENSOR("  ", "Voltage", this->voltage_);
  LOG_BINARY_SENSOR("  ", "Charging", this->charging_);
  LOG_BINARY_SENSOR("  ", "USB power", this->usb_power_);
}

}  // namespace axp2101_battery
}  // namespace esphome
