"""Config flow: add a Panel by its ESPHome node name. Options flow: Layout and Tile entities."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.helpers import selector

from .const import (
    CONF_LAYOUT,
    CONF_PANEL_NAME,
    CONF_TILES,
    CONF_WEATHER,
    DEFAULT_PANEL_NAME,
    DOMAIN,
)
from .layout import DEFAULT_LAYOUT, PRESETS, TOGGLE_DOMAINS, dashboard_from_entry, validate


class EspTouchPanelConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return EspTouchPanelOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_PANEL_NAME])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=user_input[CONF_PANEL_NAME],
                data=user_input,
                options={CONF_LAYOUT: DEFAULT_LAYOUT, CONF_TILES: [None] * 4},
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_PANEL_NAME, default=DEFAULT_PANEL_NAME): str}
            ),
        )


class EspTouchPanelOptionsFlow(OptionsFlow):
    """Pick a Layout preset, then an entity for each of its Tiles."""

    def __init__(self) -> None:
        self._layout = DEFAULT_LAYOUT
        self._weather: str | None = None

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        current, _ = dashboard_from_entry(self.config_entry.data, self.config_entry.options)
        if user_input is not None:
            self._layout = user_input[CONF_LAYOUT]
            self._weather = user_input.get(CONF_WEATHER)
            return await self.async_step_tiles()
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                {
                    vol.Required(CONF_LAYOUT, default=current): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=list(PRESETS),
                            translation_key="layout",
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    vol.Optional(CONF_WEATHER): selector.EntitySelector(
                        selector.EntitySelectorConfig(domain="weather")
                    ),
                }
                ),
                {CONF_WEATHER: self.config_entry.options.get(CONF_WEATHER)},
            ),
        )

    async def async_step_tiles(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        count = len(PRESETS[self._layout])
        keys = [f"tile_{i}" for i in range(1, count + 1)]
        errors: dict[str, str] = {}
        if user_input is not None:
            tiles = [user_input.get(key) for key in keys]
            if error := validate(self._layout, tiles):
                errors["base"] = error
            else:
                data = {CONF_LAYOUT: self._layout, CONF_TILES: tiles}
                if self._weather:
                    data[CONF_WEATHER] = self._weather
                return self.async_create_entry(data=data)
        _, current = dashboard_from_entry(self.config_entry.data, self.config_entry.options)
        current = (current + [None] * count)[:count]
        picker = selector.EntitySelector(
            selector.EntitySelectorConfig(domain=list(TOGGLE_DOMAINS))
        )
        schema = vol.Schema({vol.Optional(key): picker for key in keys})
        suggested = {k: e for k, e in zip(keys, current) if e}
        return self.async_show_form(
            step_id="tiles",
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
            errors=errors,
            description_placeholders={"count": str(count)},
        )
