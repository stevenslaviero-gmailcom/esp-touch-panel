"""Timer tile and finished-timer alert for the Panel (ticket 15).

Holds the pure logic (timer_logic.h, unit tested on a computer) so the YAML can use it from lambdas. The
voice_assistant's timer triggers, the Timer tile's text and the alert screen are in the YAML.
"""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.const import CONF_ID

CODEOWNERS = []

timers_ns = cg.esphome_ns.namespace("panel_timers")
PanelTimers = timers_ns.class_("PanelTimers", cg.Component)

CONFIG_SCHEMA = cv.Schema({cv.GenerateID(): cv.declare_id(PanelTimers)}).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
