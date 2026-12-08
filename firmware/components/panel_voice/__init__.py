"""Voice on demand for the Panel (ticket 13): the Listening screen's stages, mic mute and the Status bar mic.

Holds the pure logic (voice_logic.h, unit tested on a computer) so the YAML can use it from lambdas. The
voice_assistant, the Listening screen widgets and the touch handling are in the YAML.
"""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.const import CONF_ID

CODEOWNERS = []

voice_ns = cg.esphome_ns.namespace("panel_voice")
PanelVoice = voice_ns.class_("PanelVoice", cg.Component)

CONFIG_SCHEMA = cv.Schema({cv.GenerateID(): cv.declare_id(PanelVoice)}).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
