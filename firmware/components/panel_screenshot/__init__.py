"""Screenshot of the Panel's screen, served to Home Assistant as a camera entity (ticket 20).

A software camera: no sensor, no esp32_camera. It implements ESPHome's native camera interface, so Home
Assistant's ESPHome integration creates the camera entity itself and asks for a picture when it is opened.
"""

import esphome.codegen as cg
from esphome.components import camera_encoder
import esphome.config_validation as cv
from esphome.const import CONF_ID
from esphome.core.entity_helpers import setup_entity

CODEOWNERS = []
DEPENDENCIES = ["lvgl", "camera_encoder"]
AUTO_LOAD = ["camera"]

CONF_ENCODER = "encoder"

camera_ns = cg.esphome_ns.namespace("camera")
screenshot_ns = cg.esphome_ns.namespace("panel_screenshot")
PanelScreenshot = screenshot_ns.class_("PanelScreenshot", camera_ns.class_("Camera", cg.EntityBase, cg.Component))

CONFIG_SCHEMA = cv.ENTITY_BASE_SCHEMA.extend(
    {
        cv.GenerateID(): cv.declare_id(PanelScreenshot),
        cv.Required(CONF_ENCODER): cv.use_id(camera_encoder.ESP32CameraJPEGEncoder),
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    cg.add_define("USE_CAMERA")
    # LVGL's snapshot (render an object to a buffer) is off in ESPHome's LVGL build.
    cg.add_build_flag("-DLV_USE_SNAPSHOT=1")
    var = cg.new_Pvariable(config[CONF_ID])
    await setup_entity(var, config, "camera")
    await cg.register_component(var, config)
    cg.add(var.set_encoder(await cg.get_variable(config[CONF_ENCODER])))
