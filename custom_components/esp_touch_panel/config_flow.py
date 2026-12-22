"""Config flow: add a Panel by its ESPHome node name. Options flow: only points to the Touch Panel Editor, where everything is edited."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)

from .const import (
    CONF_DASHBOARDS,
    CONF_LAYOUT,
    CONF_NAME,
    CONF_PANEL_NAME,
    CONF_TILES,
    DEFAULT_PANEL_NAME,
    DOMAIN,
    HOME_NAME,
)
from .layout import DEFAULT_LAYOUT


class EspTouchPanelConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return EspTouchPanelOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            # ESPHome node names are lower case, and the event and service names are built from this one.
            name = user_input[CONF_PANEL_NAME].strip().lower()
            await self.async_set_unique_id(name)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=name,
                data={**user_input, CONF_PANEL_NAME: name},
                options={CONF_DASHBOARDS: [{CONF_NAME: HOME_NAME, CONF_LAYOUT: DEFAULT_LAYOUT, CONF_TILES: [None] * 4}]},
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_PANEL_NAME, default=DEFAULT_PANEL_NAME): str}
            ),
        )


class EspTouchPanelOptionsFlow(OptionsFlow):
    """Nothing is edited here: Dashboards, Tiles and the settings for the whole home are in the Touch Panel Editor."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> Any:
        if user_input is not None:
            return self.async_create_entry(data=dict(self.config_entry.options))  # unchanged
        return self.async_show_form(step_id="init", data_schema=vol.Schema({}))
