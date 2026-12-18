"""Config flow: add a Panel by its ESPHome node name. Options flow: the settings (Dashboards and Tiles are edited in the Touch Panel Editor)."""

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
    CONF_DASHBOARDS,
    CONF_LAYOUT,
    CONF_NAME,
    CONF_PANEL_NAME,
    CONF_ROOM_ENTITY,
    CONF_TILES,
    CONF_VOICE_LIST,
    CONF_WEATHER,
    DEFAULT_PANEL_NAME,
    DOMAIN,
    HOME_NAME,
)
from .layout import (
    DEFAULT_LAYOUT,
    dashboards_from_entry,
)
from .voice_list import async_find_voice_list_clash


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
                options={CONF_DASHBOARDS: [{CONF_NAME: HOME_NAME, CONF_LAYOUT: DEFAULT_LAYOUT, CONF_TILES: [None] * 4}]},
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_PANEL_NAME, default=DEFAULT_PANEL_NAME): str}
            ),
        )


class EspTouchPanelOptionsFlow(OptionsFlow):
    """The settings for the whole home: the weather entity, the Room source and the Voice list.

    Dashboards and their Tiles are edited in the Touch Panel Editor (ADR 0008), not here. Each Configure session makes
    one change and saves the Dashboards as they are stored.
    """

    def __init__(self) -> None:
        self._dashboards: list[dict[str, Any]] | None = None

    @property
    def dashboards(self) -> list[dict[str, Any]]:
        if self._dashboards is None:
            self._dashboards = dashboards_from_entry(
                self.config_entry.data, self.config_entry.options
            )
        return self._dashboards

    def _save(self, **changed: Any) -> Any:
        """Save the Dashboards and the optional settings; `changed` replaces a setting (empty clears it)."""
        data: dict[str, Any] = {CONF_DASHBOARDS: self.dashboards}
        for key in (CONF_WEATHER, CONF_VOICE_LIST, CONF_ROOM_ENTITY):
            if value := changed.get(key, self.config_entry.options.get(key)):
                data[key] = value
        return self.async_create_entry(data=data)

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> Any:
        return self.async_show_menu(step_id="init", menu_options=["weather", "room_source", "voice_list"])

    async def async_step_weather(self, user_input: dict[str, Any] | None = None) -> Any:
        if user_input is not None:
            return self._save(**{CONF_WEATHER: user_input.get(CONF_WEATHER)})
        return self.async_show_form(
            step_id="weather",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Optional(CONF_WEATHER): selector.EntitySelector(
                            selector.EntitySelectorConfig(domain="weather")
                        )
                    }
                ),
                {CONF_WEATHER: self.config_entry.options.get(CONF_WEATHER)},
            ),
        )

    async def async_step_room_source(self, user_input: dict[str, Any] | None = None) -> Any:
        """The sensor that says which Room the Panel is in (Bermuda's Area sensor for the Panel's beacon)."""
        if user_input is not None:
            return self._save(**{CONF_ROOM_ENTITY: user_input.get(CONF_ROOM_ENTITY)})
        return self.async_show_form(
            step_id="room_source",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Optional(CONF_ROOM_ENTITY): selector.EntitySelector(
                            selector.EntitySelectorConfig(domain="sensor")
                        )
                    }
                ),
                {CONF_ROOM_ENTITY: self.config_entry.options.get(CONF_ROOM_ENTITY)},
            ),
        )

    async def async_step_voice_list(self, user_input: dict[str, Any] | None = None) -> Any:
        """The to-do list that answers to the spoken word "list" (ADR 0007); the integration applies it on reload."""
        errors: dict[str, str] = {}
        placeholders = {"entity": ""}
        chosen = (user_input or {}).get(CONF_VOICE_LIST)
        if user_input is not None:
            if chosen and (clash := await async_find_voice_list_clash(self.hass, self.config_entry, chosen)):
                errors[CONF_VOICE_LIST], placeholders["entity"] = clash
            else:
                return self._save(**{CONF_VOICE_LIST: chosen})
        return self.async_show_form(
            step_id="voice_list",
            errors=errors,
            description_placeholders=placeholders,
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Optional(CONF_VOICE_LIST): selector.EntitySelector(
                            selector.EntitySelectorConfig(domain="todo")
                        )
                    }
                ),
                {CONF_VOICE_LIST: chosen or self.config_entry.options.get(CONF_VOICE_LIST)},
            ),
        )
