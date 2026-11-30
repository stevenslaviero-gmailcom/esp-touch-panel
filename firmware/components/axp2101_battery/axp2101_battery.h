#pragma once

#include "esphome/components/binary_sensor/binary_sensor.h"
#include "esphome/components/i2c/i2c.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/core/component.h"

namespace esphome {
namespace axp2101_battery {

class AXP2101Battery : public PollingComponent, public i2c::I2CDevice {
 public:
  void set_percentage_sensor(sensor::Sensor *s) { this->percentage_ = s; }
  void set_voltage_sensor(sensor::Sensor *s) { this->voltage_ = s; }
  void set_charging_sensor(binary_sensor::BinarySensor *s) { this->charging_ = s; }
  void set_usb_power_sensor(binary_sensor::BinarySensor *s) { this->usb_power_ = s; }

  void setup() override;
  void update() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::DATA; }

 protected:
  sensor::Sensor *percentage_{nullptr};
  sensor::Sensor *voltage_{nullptr};
  binary_sensor::BinarySensor *charging_{nullptr};
  binary_sensor::BinarySensor *usb_power_{nullptr};
};

}  // namespace axp2101_battery
}  // namespace esphome
