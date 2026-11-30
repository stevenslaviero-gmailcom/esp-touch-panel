"""Battery readout for the X-Powers AXP2101 power chip (not in core ESPHome)."""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import binary_sensor, i2c, sensor
from esphome.const import (
    CONF_ID,
    DEVICE_CLASS_BATTERY,
    DEVICE_CLASS_BATTERY_CHARGING,
    DEVICE_CLASS_VOLTAGE,
    STATE_CLASS_MEASUREMENT,
    UNIT_PERCENT,
    UNIT_VOLT,
)

CODEOWNERS = []
DEPENDENCIES = ["i2c"]
AUTO_LOAD = ["sensor", "binary_sensor"]

CONF_PERCENTAGE = "percentage"
CONF_VOLTAGE = "voltage"
CONF_CHARGING = "charging"
CONF_USB_POWER = "usb_power"

axp_ns = cg.esphome_ns.namespace("axp2101_battery")
AXP2101Battery = axp_ns.class_("AXP2101Battery", cg.PollingComponent, i2c.I2CDevice)

CONFIG_SCHEMA = (
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(AXP2101Battery),
            cv.Optional(CONF_PERCENTAGE): sensor.sensor_schema(
                unit_of_measurement=UNIT_PERCENT,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_BATTERY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_VOLTAGE): sensor.sensor_schema(
                unit_of_measurement=UNIT_VOLT,
                accuracy_decimals=2,
                device_class=DEVICE_CLASS_VOLTAGE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_CHARGING): binary_sensor.binary_sensor_schema(
                device_class=DEVICE_CLASS_BATTERY_CHARGING
            ),
            cv.Optional(CONF_USB_POWER): binary_sensor.binary_sensor_schema(),
        }
    )
    .extend(cv.polling_component_schema("10s"))
    .extend(i2c.i2c_device_schema(0x34))
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await i2c.register_i2c_device(var, config)
    if conf := config.get(CONF_PERCENTAGE):
        cg.add(var.set_percentage_sensor(await sensor.new_sensor(conf)))
    if conf := config.get(CONF_VOLTAGE):
        cg.add(var.set_voltage_sensor(await sensor.new_sensor(conf)))
    if conf := config.get(CONF_CHARGING):
        cg.add(var.set_charging_sensor(await binary_sensor.new_binary_sensor(conf)))
    if conf := config.get(CONF_USB_POWER):
        cg.add(var.set_usb_power_sensor(await binary_sensor.new_binary_sensor(conf)))
