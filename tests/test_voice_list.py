"""Ticket 25: the owner picks a Voice list in the options and the integration gives it the alias "list" and exposure.

Seam: the options flow plus the entity registry and Assist exposure settings (real ones, fake to-do entities).
"""

import pytest
from homeassistant.components.homeassistant.exposed_entities import (
    async_expose_entity,
    async_get_entity_settings,
)
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN

SHOPPING = "todo.shopping"
CHORES = "todo.chores"


@pytest.fixture(autouse=True)
async def _assist_exposure(hass):
    assert await async_setup_component(hass, "homeassistant", {})


def add_todo(hass, object_id: str, aliases=()) -> str:
    """A to-do entity as the registry knows it (and its state)."""
    entity_id = f"todo.{object_id}"
    er.async_get(hass).async_get_or_create("todo", "test", object_id, suggested_object_id=object_id)
    if aliases:
        er.async_get(hass).async_update_entity(entity_id, aliases=set(aliases))
    hass.states.async_set(entity_id, "0", {"friendly_name": object_id.title()})
    return entity_id


def aliases(hass, entity_id) -> set[str]:
    return set(er.async_get(hass).async_get(entity_id).aliases)


def exposed(hass, entity_id) -> bool | None:
    """The owner-visible Assist exposure of the entity, None when never set."""
    return async_get_entity_settings(hass, entity_id).get("conversation", {}).get("should_expose")


async def setup_panel(hass, options=None, panel="esp-touch-panel"):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": panel},
        unique_id=panel,
        options=options or {"dashboards": [{"name": "Home", "layout": "four", "tiles": [None] * 4}]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def choose_voice_list(hass, entry, entity_id):
    """Drive the options menu: Voice list, then the picker (None leaves it empty)."""
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert "voice_list" in result["menu_options"]
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "voice_list"})
    assert result["step_id"] == "voice_list"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"voice_list": entity_id} if entity_id else {}
    )
    await hass.async_block_till_done()
    return result


async def test_picker_offers_only_to_do_entities_and_may_stay_empty(hass):
    entry = await setup_panel(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "voice_list"})

    (selector,) = [v for k, v in result["data_schema"].schema.items() if k == "voice_list"]
    assert selector.config["domain"] == ["todo"]
    assert result["data_schema"]({}) == {}  # optional

    result = await hass.config_entries.options.async_configure(result["flow_id"], {})
    assert result["type"] == "create_entry"


async def test_choosing_a_list_adds_the_alias_and_exposure_keeping_existing_aliases(hass):
    shopping = add_todo(hass, "shopping", aliases={"groceries"})
    entry = await setup_panel(hass)

    result = await choose_voice_list(hass, entry, shopping)

    assert result["type"] == "create_entry"
    assert aliases(hass, shopping) == {"groceries", "list"}
    assert exposed(hass, shopping) is True


async def test_shopping_list_is_never_added_as_an_alias(hass):
    shopping = add_todo(hass, "shopping")
    entry = await setup_panel(hass)

    await choose_voice_list(hass, entry, shopping)

    assert "shopping list" not in {a.lower() for a in aliases(hass, shopping)}


async def test_an_exposure_the_owner_already_set_is_left_alone(hass):
    shopping = add_todo(hass, "shopping")
    async_expose_entity(hass, "conversation", shopping, True)
    entry = await setup_panel(hass)

    await choose_voice_list(hass, entry, shopping)

    assert exposed(hass, shopping) is True
    assert aliases(hass, shopping) == {"list"}


async def test_choosing_the_same_list_again_or_reloading_changes_nothing(hass):
    shopping = add_todo(hass, "shopping", aliases={"groceries"})
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)
    registry_entry = er.async_get(hass).async_get(shopping)

    await choose_voice_list(hass, entry, shopping)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert aliases(hass, shopping) == {"groceries", "list"}
    assert er.async_get(hass).async_get(shopping).modified_at == registry_entry.modified_at


async def test_an_alias_list_the_owner_already_made_is_not_duplicated_or_changed(hass):
    shopping = add_todo(hass, "shopping", aliases={"List", "groceries"})
    entry = await setup_panel(hass)

    await choose_voice_list(hass, entry, shopping)

    assert aliases(hass, shopping) == {"List", "groceries"}


async def test_saving_the_voice_list_keeps_dashboards_and_weather_and_vice_versa(hass):
    shopping = add_todo(hass, "shopping")
    hass.states.async_set("weather.home", "sunny")
    dashboards = [{"name": "Home", "layout": "four", "tiles": [None] * 4}]
    entry = await setup_panel(hass, {"dashboards": dashboards, "weather": "weather.home"})

    await choose_voice_list(hass, entry, shopping)
    assert entry.options["dashboards"] == dashboards
    assert entry.options["weather"] == "weather.home"
    assert entry.options["voice_list"] == shopping

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "weather"})
    await hass.config_entries.options.async_configure(result["flow_id"], {"weather": "weather.home"})
    await hass.async_block_till_done()
    assert entry.options["voice_list"] == shopping

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "edit_dashboard"})
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"dashboard": "0"})
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"name": "Home", "layout": "four"})
    hass.states.async_set("light.lamp", "off")
    await hass.config_entries.options.async_configure(result["flow_id"], {"tile_1": "light.lamp"})
    await hass.async_block_till_done()
    assert entry.options["voice_list"] == shopping
    assert entry.options["weather"] == "weather.home"


async def test_a_missing_to_do_entity_does_not_stop_setup(hass, caplog):
    entry = await setup_panel(hass, {"dashboards": [{"name": "Home", "layout": "four", "tiles": [None] * 4}], "voice_list": CHORES})

    assert entry.state.value == "loaded"
    assert CHORES in caplog.text


async def test_the_choice_is_applied_again_after_a_restart(hass):
    shopping = add_todo(hass, "shopping")
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.options["voice_list"] == shopping
    assert aliases(hass, shopping) == {"list"}


async def test_a_non_text_alias_marker_is_kept_and_does_not_break_setup(hass):
    """Newer Home Assistant keeps a marker object (the computed name) in the aliases, next to the text ones."""
    marker = object()
    shopping = add_todo(hass, "shopping")
    er.async_get(hass).async_update_entity(shopping, aliases={marker, "groceries"})
    entry = await setup_panel(hass)

    await choose_voice_list(hass, entry, shopping)

    assert entry.state.value == "loaded"
    assert er.async_get(hass).async_get(shopping).aliases == {marker, "groceries", "list"}


# Ticket 26: release what the integration added.


async def test_changing_the_list_releases_the_old_one_and_claims_the_new(hass):
    shopping = add_todo(hass, "shopping", aliases={"groceries"})
    chores = add_todo(hass, "chores")
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    await choose_voice_list(hass, entry, chores)

    assert aliases(hass, shopping) == {"groceries"}
    assert exposed(hass, shopping) is False
    assert aliases(hass, chores) == {"list"}
    assert exposed(hass, chores) is True


async def test_clearing_removes_only_what_was_added(hass):
    shopping = add_todo(hass, "shopping", aliases={"groceries"})
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    await choose_voice_list(hass, entry, None)

    assert aliases(hass, shopping) == {"groceries"}
    assert exposed(hass, shopping) is False


async def test_deleting_the_panel_removes_only_what_was_added(hass):
    shopping = add_todo(hass, "shopping", aliases={"groceries"})
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()

    assert aliases(hass, shopping) == {"groceries"}
    assert exposed(hass, shopping) is False


async def test_an_owners_own_alias_list_survives_release(hass):
    shopping = add_todo(hass, "shopping", aliases={"list"})
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    await choose_voice_list(hass, entry, None)

    assert aliases(hass, shopping) == {"list"}


async def test_a_pre_existing_exposure_is_not_removed_on_release(hass):
    shopping = add_todo(hass, "shopping")
    async_expose_entity(hass, "conversation", shopping, True)
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    await choose_voice_list(hass, entry, None)

    assert exposed(hass, shopping) is True
    assert aliases(hass, shopping) == set()


async def test_releasing_an_entity_gone_from_the_registry_does_not_raise(hass):
    shopping = add_todo(hass, "shopping")
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)
    er.async_get(hass).async_remove(shopping)

    await choose_voice_list(hass, entry, None)
    assert entry.state.value == "loaded"

    assert await hass.config_entries.async_remove(entry.entry_id)


async def test_an_owners_own_alias_and_exposure_survive_a_change_and_a_panel_delete(hass):
    shopping = add_todo(hass, "shopping", aliases={"list"})
    async_expose_entity(hass, "conversation", shopping, True)
    chores = add_todo(hass, "chores")
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    await choose_voice_list(hass, entry, chores)
    assert aliases(hass, shopping) == {"list"}
    assert exposed(hass, shopping) is True

    await choose_voice_list(hass, entry, shopping)
    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert aliases(hass, shopping) == {"list"}
    assert exposed(hass, shopping) is True


async def test_one_panel_does_not_release_what_another_added(hass):
    shopping = add_todo(hass, "shopping")
    first = await setup_panel(hass, panel="panel-a")
    second = await setup_panel(hass, panel="panel-b")
    await choose_voice_list(hass, first, shopping)

    await choose_voice_list(hass, second, None)

    assert aliases(hass, shopping) == {"list"}
    assert exposed(hass, shopping) is True


async def test_a_record_from_before_entries_were_noted_is_released_by_its_only_panel(hass):
    from custom_components.esp_touch_panel.voice_list import _store

    shopping = add_todo(hass, "shopping")
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)
    await _store(hass).async_save({shopping: {"alias": True, "exposure": True}})  # as 0.17.x wrote it

    await choose_voice_list(hass, entry, None)

    assert aliases(hass, shopping) == set()
    assert exposed(hass, shopping) is False


async def test_a_legacy_record_is_not_released_by_a_panel_that_is_not_using_that_list(hass):
    from custom_components.esp_touch_panel.voice_list import _store

    shopping = add_todo(hass, "shopping")
    first = await setup_panel(hass, panel="panel-a")
    second = await setup_panel(hass, panel="panel-b")
    await choose_voice_list(hass, first, shopping)
    await _store(hass).async_save({shopping: {"alias": True, "exposure": True}})

    await choose_voice_list(hass, second, None)

    assert aliases(hass, shopping) == {"list"}


# Ticket 27: a clashing choice is refused, naming the entity, and changes nothing.


def refused(result):
    """The picker's error and the entity it names (None when the choice was accepted)."""
    if result["type"] != "form":
        return None
    return result["errors"].get("voice_list"), result["description_placeholders"]["entity"]


async def test_a_list_alias_on_another_entity_that_we_did_not_add_is_refused_naming_it(hass):
    shopping = add_todo(hass, "shopping")
    chores = add_todo(hass, "chores", aliases=("list",))
    entry = await setup_panel(hass)

    result = await choose_voice_list(hass, entry, shopping)

    assert refused(result) == ("alias_taken", chores)
    assert aliases(hass, shopping) == set()
    assert exposed(hass, shopping) is None
    assert aliases(hass, chores) == {"list"}
    assert "voice_list" not in entry.options


async def test_the_alias_check_ignores_case(hass):
    shopping = add_todo(hass, "shopping")
    chores = add_todo(hass, "chores", aliases=("LIST",))
    entry = await setup_panel(hass)

    assert refused(await choose_voice_list(hass, entry, shopping)) == ("alias_taken", chores)


async def test_a_refused_choice_leaves_the_previous_choice_intact(hass):
    shopping = add_todo(hass, "shopping")
    chores = add_todo(hass, "chores")
    errands = add_todo(hass, "errands")
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)
    er.async_get(hass).async_update_entity(errands, aliases={"list"})

    result = await choose_voice_list(hass, entry, chores)

    assert refused(result) == ("alias_taken", errands)
    assert entry.options["voice_list"] == shopping
    assert aliases(hass, shopping) == {"list"}
    assert exposed(hass, shopping) is True
    assert aliases(hass, chores) == set()
    assert exposed(hass, chores) is None


async def test_a_different_panel_having_chosen_another_list_is_refused_naming_that_list(hass):
    shopping = add_todo(hass, "shopping")
    chores = add_todo(hass, "chores")
    first = await setup_panel(hass, panel="panel-a")
    second = await setup_panel(hass, panel="panel-b")
    await choose_voice_list(hass, first, shopping)

    result = await choose_voice_list(hass, second, chores)

    assert refused(result) == ("other_panel", shopping)
    assert aliases(hass, chores) == set()
    assert exposed(hass, chores) is None
    assert "voice_list" not in second.options
    assert aliases(hass, shopping) == {"list"}


async def test_choosing_the_list_this_panel_already_holds_is_not_refused(hass):
    shopping = add_todo(hass, "shopping")
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    result = await choose_voice_list(hass, entry, shopping)

    assert result["type"] == "create_entry"
    assert aliases(hass, shopping) == {"list"}


async def test_two_panels_may_choose_the_same_list(hass):
    shopping = add_todo(hass, "shopping")
    first = await setup_panel(hass, panel="panel-a")
    second = await setup_panel(hass, panel="panel-b")
    await choose_voice_list(hass, first, shopping)

    result = await choose_voice_list(hass, second, shopping)

    assert result["type"] == "create_entry"


async def test_changing_to_a_list_is_not_refused_by_the_alias_we_added_to_the_old_one(hass):
    shopping = add_todo(hass, "shopping")
    chores = add_todo(hass, "chores")
    entry = await setup_panel(hass)
    await choose_voice_list(hass, entry, shopping)

    result = await choose_voice_list(hass, entry, chores)

    assert result["type"] == "create_entry"
    assert aliases(hass, chores) == {"list"}
    assert aliases(hass, shopping) == set()


async def test_a_disabled_entity_carrying_list_still_clashes(hass):
    shopping = add_todo(hass, "shopping")
    chores = add_todo(hass, "chores", aliases=("list",))
    er.async_get(hass).async_update_entity(chores, disabled_by=er.RegistryEntryDisabler.USER)
    entry = await setup_panel(hass)

    assert refused(await choose_voice_list(hass, entry, shopping)) == ("alias_taken", chores)
