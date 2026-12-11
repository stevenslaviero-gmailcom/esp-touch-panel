"""Text the Panel's font can draw (ticket 30).

Holds the pure logic (text_logic.h, unit tested on a computer) so the YAML can use it from lambdas: a Nickname may hold
characters the font has no glyph for, and those are shown as "?" instead of blank.
"""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.const import CONF_ID

CODEOWNERS = []

text_ns = cg.esphome_ns.namespace("panel_text")
PanelText = text_ns.class_("PanelText", cg.Component)

CONFIG_SCHEMA = cv.Schema({cv.GenerateID(): cv.declare_id(PanelText)}).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
