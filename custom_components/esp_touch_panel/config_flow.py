"""Config flow: add a Panel by its ESPHome node name and pick Tile 1's entity."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers import selector

from .const import CONF_ENTITY_ID, CONF_PANEL_NAME, DEFAULT_PANEL_NAME, DOMAIN


class EspTouchPanelConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_PANEL_NAME])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=user_input[CONF_PANEL_NAME], data=user_input
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_PANEL_NAME, default=DEFAULT_PANEL_NAME
                    ): str,
                    vol.Required(CONF_ENTITY_ID): selector.EntitySelector(
                        selector.EntitySelectorConfig(
                            domain=["light", "switch", "input_boolean", "fan"]
                        )
                    ),
                }
            ),
        )
