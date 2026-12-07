"""Screen power for the Panel (ticket 11): dim after 30 s without touch, sleep after 2 minutes.

Holds the pure timing and brightness logic (power_logic.h, unit tested on a computer) so the YAML can use it
from lambdas. The display, the touch handling and the Quick settings strip are in the YAML.
"""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.const import CONF_ID

CODEOWNERS = []

power_ns = cg.esphome_ns.namespace("panel_power")
PanelPower = power_ns.class_("PanelPower", cg.Component)

CONFIG_SCHEMA = cv.Schema({cv.GenerateID(): cv.declare_id(PanelPower)}).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
