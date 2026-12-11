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

from .colours import COLOUR_NAMES
from .icons import ICON_NAMES
from .const import (
    CONF_DASHBOARDS,
    CONF_LAYOUT,
    CONF_NAME,
    CONF_COLOUR,
    CONF_ICON,
    CONF_NICKNAME,
    CONF_PANEL_NAME,
    CONF_ROOM,
    CONF_ROOM_ENTITY,
    CONF_TILE_OPTIONS,
    CONF_TILES,
    CONF_TIMER_TILE,
    CONF_VOICE_LIST,
    CONF_WEATHER,
    DEFAULT_PANEL_NAME,
    DOMAIN,
    HOME_NAME,
    TIMER_TILE,
)
from .layout import (
    DEFAULT_LAYOUT,
    MAX_DASHBOARDS,
    NICKNAME_MAX,
    PRESETS,
    TILE_DOMAINS,
    dashboards_from_entry,
    colour_of,
    icon_of,
    nickname_of,
    validate,
    validate_dashboards,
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
    """Manage Dashboards: add, edit (rename, Layout, Tile entities), remove, reorder; set the weather.

    Home is always the first Dashboard: it cannot be removed or moved, and nothing goes before it.
    Each Configure session makes one change and saves the whole Dashboard list.
    """

    def __init__(self) -> None:
        self._dashboards: list[dict[str, Any]] | None = None
        self._editing: int | None = None  # index being edited; None while adding
        self._name = ""
        self._layout = DEFAULT_LAYOUT
        self._room: str | None = None  # the area the Dashboard being added or edited is linked to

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

    def _choices(self, first: int = 0) -> selector.SelectSelector:
        """Dashboards by index (as text), from `first`: Home (0) is left out where it is protected."""
        return selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[
                    {"value": str(i), "label": d[CONF_NAME]}
                    for i, d in enumerate(self.dashboards)
                    if i >= first
                ],
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        )

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> Any:
        options = []
        if len(self.dashboards) < MAX_DASHBOARDS:
            options.append("add_dashboard")
        options.append("edit_dashboard")
        if len(self.dashboards) > 1:
            options += ["remove_dashboard", "move_dashboard"]
        options += ["weather", "room_source", "voice_list"]
        return self.async_show_menu(step_id="init", menu_options=options)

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

    async def async_step_add_dashboard(self, user_input: dict[str, Any] | None = None) -> Any:
        self._editing = None
        self._name = f"Dashboard {len(self.dashboards) + 1}"
        self._layout = DEFAULT_LAYOUT
        self._room = None
        return await self.async_step_dashboard()

    async def async_step_edit_dashboard(self, user_input: dict[str, Any] | None = None) -> Any:
        if user_input is not None:
            self._editing = int(user_input["dashboard"])
            self._name = self.dashboards[self._editing][CONF_NAME]
            self._layout = self.dashboards[self._editing][CONF_LAYOUT]
            self._room = self.dashboards[self._editing].get(CONF_ROOM)
            return await self.async_step_dashboard()
        return self.async_show_form(
            step_id="edit_dashboard",
            data_schema=vol.Schema({vol.Required("dashboard"): self._choices()}),
        )

    async def async_step_dashboard(self, user_input: dict[str, Any] | None = None) -> Any:
        """Name, Layout and Room of the Dashboard being added or edited. Home has no Room: it is the fallback."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if not user_input[CONF_NAME].strip():
                errors["base"] = "name_required"
            else:
                self._name = user_input[CONF_NAME].strip()
                self._layout = user_input[CONF_LAYOUT]
                self._room = None if self._editing == 0 else (user_input.get(CONF_ROOM) or None)
                return await self.async_step_tiles()
        schema = {
            vol.Required(CONF_NAME, default=self._name): str,
            vol.Required(CONF_LAYOUT, default=self._layout): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(PRESETS),
                    translation_key="layout",
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
        }
        if self._editing != 0:
            schema[vol.Optional(CONF_ROOM)] = selector.AreaSelector()
        return self.async_show_form(
            step_id="dashboard",
            errors=errors,
            data_schema=self.add_suggested_values_to_schema(vol.Schema(schema), {CONF_ROOM: self._room}),
        )

    async def async_step_tiles(self, user_input: dict[str, Any] | None = None) -> Any:
        count = len(PRESETS[self._layout])
        keys = [f"tile_{i}" for i in range(1, count + 1)]
        nickname_keys = [f"nickname_{i}" for i in range(1, count + 1)]
        colour_keys = [f"colour_{i}" for i in range(1, count + 1)]
        icon_keys = [f"icon_{i}" for i in range(1, count + 1)]
        errors: dict[str, str] = {}
        if user_input is not None:
            tiles = [user_input.get(key) for key in keys]
            # Nicknames: trimmed, blank means none, and a Tile that is "Not set" keeps none.
            nicknames = [(user_input.get(key) or "").strip() or None for key in nickname_keys]
            for key, nickname in zip(nickname_keys, nicknames):
                if nickname and len(nickname) > NICKNAME_MAX:
                    errors[key] = "nickname_too_long"
            # One Tile of the Dashboard can be the Timer tile (ticket 15); it replaces any entity picked for it.
            timer = user_input.get(CONF_TIMER_TILE, "none")
            if timer != "none" and 1 <= int(timer) <= count:
                tiles[int(timer) - 1] = TIMER_TILE
            dashboard = {CONF_NAME: self._name, CONF_LAYOUT: self._layout, CONF_TILES: tiles}
            colours = [user_input.get(key) or None for key in colour_keys]
            icons = [user_input.get(key) or None for key in icon_keys]
            tile_options = [
                {
                    key: value
                    for key, value in ((CONF_NICKNAME, nickname), (CONF_COLOUR, colour), (CONF_ICON, icon))
                    if value
                }
                or None
                for nickname, colour, icon in zip(nicknames, colours, icons)
            ]
            tile_options = [options if tile else None for options, tile in zip(tile_options, tiles)]
            if any(tile_options):
                dashboard[CONF_TILE_OPTIONS] = tile_options
            if self._room:
                dashboard[CONF_ROOM] = self._room
            updated = list(self.dashboards)
            if self._editing is None:
                updated.append(dashboard)
            else:
                updated[self._editing] = dashboard
            if error := validate(self._layout, tiles) or validate_dashboards(updated):
                errors["base"] = error
            if not errors:
                self._dashboards = updated
                return self._save()
        current = [] if self._editing is None else self.dashboards[self._editing][CONF_TILES]
        current = (current + [None] * count)[:count]
        picker = selector.EntitySelector(
            selector.EntitySelectorConfig(domain=list(TILE_DOMAINS))
        )
        colour_picker = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=list(COLOUR_NAMES), translation_key="tile_colour", mode=selector.SelectSelectorMode.DROPDOWN
            )
        )
        icon_picker = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=list(ICON_NAMES), translation_key="tile_icon", mode=selector.SelectSelectorMode.DROPDOWN
            )
        )
        schema = vol.Schema(
            {
                **{
                    field: validator
                    for tile_key, nickname_key, colour_key, icon_key in zip(keys, nickname_keys, colour_keys, icon_keys)
                    for field, validator in (
                        (vol.Optional(tile_key), picker),
                        (vol.Optional(nickname_key), str),
                        (vol.Optional(colour_key), colour_picker),
                        (vol.Optional(icon_key), icon_picker),
                    )
                },
                vol.Optional(CONF_TIMER_TILE, default="none"): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=["none", *(str(i) for i in range(1, count + 1))],
                        translation_key="timer_tile",
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
            }
        )
        suggested = {k: e for k, e in zip(keys, current) if e and e != TIMER_TILE}
        if self._editing is not None:  # a Dashboard being added has no Nicknames or colours yet
            for position, (key, colour_key, icon_key) in enumerate(zip(nickname_keys, colour_keys, icon_keys)):
                if nickname := nickname_of(self.dashboards[self._editing], position):
                    suggested[key] = nickname
                if colour := colour_of(self.dashboards[self._editing], position):
                    suggested[colour_key] = colour
                if icon := icon_of(self.dashboards[self._editing], position):
                    suggested[icon_key] = icon
        if TIMER_TILE in current:
            suggested[CONF_TIMER_TILE] = str(current.index(TIMER_TILE) + 1)
        if user_input is not None:  # a refused form comes back as the owner typed it
            suggested = {k: v for k, v in user_input.items() if v}
        return self.async_show_form(
            step_id="tiles",
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
            errors=errors,
            description_placeholders={"count": str(count), "name": self._name},
        )

    async def async_step_remove_dashboard(self, user_input: dict[str, Any] | None = None) -> Any:
        if user_input is not None:
            del self.dashboards[int(user_input["dashboard"])]
            return self._save()
        return self.async_show_form(
            step_id="remove_dashboard",
            data_schema=vol.Schema({vol.Required("dashboard"): self._choices(first=1)}),
        )

    async def async_step_move_dashboard(self, user_input: dict[str, Any] | None = None) -> Any:
        """Move a Dashboard to a position (1-based). Home is position 1 and stays there."""
        if user_input is not None:
            moved = self.dashboards.pop(int(user_input["dashboard"]))
            self.dashboards.insert(int(user_input["position"]) - 1, moved)
            return self._save()
        positions = [str(p) for p in range(2, len(self.dashboards) + 1)]
        return self.async_show_form(
            step_id="move_dashboard",
            data_schema=vol.Schema(
                {
                    vol.Required("dashboard"): self._choices(first=1),
                    vol.Required("position"): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=positions, mode=selector.SelectSelectorMode.DROPDOWN
                        )
                    ),
                }
            ),
        )
