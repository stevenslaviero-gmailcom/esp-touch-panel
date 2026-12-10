"""Ticket 16: a List tile shows a to-do list; its Detail view ticks items off by touch."""

from homeassistant.core import ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN
from custom_components.esp_touch_panel.layout import validate

LIST = "todo.shopping"
ATTRS = {"friendly_name": "Shopping"}


class FakeTodo:
    """Home Assistant's to-do actions over one list: get_items (with a response) and update_item."""

    def __init__(self, hass, items: list[str], entity_id: str = LIST, attrs=ATTRS) -> None:
        self.hass, self.entity_id, self.attrs = hass, entity_id, attrs
        self.open = [(f"uid-{s}", s) for s in items]
        self.done: list[str] = []
        self.get_calls: list[dict] = []
        self.update_calls: list[dict] = []
        self.fail_updates = False
        hass.services.async_register("todo", "get_items", self._get_items, supports_response=SupportsResponse.ONLY)
        hass.services.async_register("todo", "update_item", self._update_item)
        self.publish()

    def publish(self) -> None:
        """What the real entity does after any change: its state is the number of open items."""
        self.hass.states.async_set(self.entity_id, str(len(self.open)), self.attrs)

    def add(self, summary: str) -> None:
        self.open.append((f"uid-{summary}", summary))
        self.publish()

    async def _get_items(self, call: ServiceCall):
        self.get_calls.append(dict(call.data))
        return {self.entity_id: {"items": [{"uid": u, "summary": s, "status": "needs_action"} for u, s in self.open]}}

    async def _update_item(self, call: ServiceCall) -> None:
        self.update_calls.append(dict(call.data))
        if self.fail_updates:
            raise HomeAssistantError("the list is read-only")
        if call.data.get("status") == "completed":
            for uid, summary in list(self.open):
                if call.data["item"] in (uid, summary):
                    self.open.remove((uid, summary))
                    self.done.append(summary)
        self.publish()


async def setup_panel(hass, tiles):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options={"layout": "four", "tiles": tiles},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def show_list(hass, fake_panel, items, **kw):
    todo = FakeTodo(hass, items, **kw)
    await setup_panel(hass, [LIST, None, None, None])
    await fake_panel.connect()
    return todo


async def open_list(hass, fake_panel, items, **kw):
    todo = await show_list(hass, fake_panel, items, **kw)
    await fake_panel.tap(1)
    await hass.async_block_till_done(wait_background_tasks=True)
    return todo


def test_a_to_do_list_is_a_valid_tile_entity():
    assert validate("four", [LIST, None, None, None]) is None


async def test_list_tile_shows_the_open_items(hass, fake_panel):
    todo = await show_list(hass, fake_panel, ["Milk", "Eggs"])

    tile = fake_panel.tiles[1]
    assert tile["label"] == "Shopping"
    assert tile["value"] == "Milk\nEggs"
    assert tile["is_on"] is False
    assert todo.get_calls[0]["status"] == "needs_action"  # only open items


async def test_list_tile_shows_three_items_and_how_many_more(hass, fake_panel):
    await show_list(hass, fake_panel, ["A", "B", "C", "D", "E"])

    assert fake_panel.tiles[1]["value"] == "A\nB\nC\n+2 more"


async def test_list_tile_with_nothing_to_do(hass, fake_panel):
    await show_list(hass, fake_panel, [])

    assert fake_panel.tiles[1]["value"] == "All done"


async def test_list_tile_unavailable(hass, fake_panel):
    hass.states.async_set(LIST, "unavailable", ATTRS)
    await setup_panel(hass, [LIST, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "Unavailable"


async def test_list_tile_when_the_items_cannot_be_read_says_so(hass, fake_panel):
    hass.states.async_set(LIST, "2", ATTRS)  # the entity exists, but there is no to-do action to ask
    await setup_panel(hass, [LIST, None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["value"] == "2 to do"


async def test_tapping_the_list_tile_opens_the_list_view(hass, fake_panel):
    await open_list(hass, fake_panel, ["Milk", "Eggs", "Bread"])

    d = fake_panel.detail
    assert d["kind"] == "todo"
    assert d["title"] == "Shopping"
    assert d["status"] == "3 to do"
    assert list(d["items"]) == ["Milk", "Eggs", "Bread"]
    assert d["note"] == ""


async def test_the_list_view_shows_six_items_and_how_many_more(hass, fake_panel):
    await open_list(hass, fake_panel, [f"Item {i}" for i in range(9)])

    d = fake_panel.detail
    assert len(d["items"]) == 6
    assert d["status"] == "9 to do"
    assert d["note"] == "+3 more"


async def test_an_empty_list_says_all_done(hass, fake_panel):
    await open_list(hass, fake_panel, [])

    d = fake_panel.detail
    assert d["status"] == "All done"
    assert list(d["items"]) == []


async def test_other_detail_views_carry_no_items(hass, fake_panel):
    await open_list(hass, fake_panel, ["Milk"])
    await fake_panel.detail_action("back")

    assert list(fake_panel.detail["items"]) == []


async def test_ticking_an_item_marks_it_done_in_home_assistant(hass, fake_panel):
    todo = await open_list(hass, fake_panel, ["Milk", "Eggs", "Bread"])

    await fake_panel.detail_action("tick", index=1)

    assert todo.update_calls == [{"entity_id": LIST, "item": "uid-Eggs", "status": "completed"}]
    assert todo.done == ["Eggs"]
    assert list(fake_panel.detail["items"]) == ["Milk", "Bread"]  # the Panel shows what is left
    assert fake_panel.detail["status"] == "2 to do"


async def test_ticking_the_last_item_shows_all_done(hass, fake_panel):
    await open_list(hass, fake_panel, ["Milk"])

    await fake_panel.detail_action("tick", index=0)

    assert fake_panel.detail["status"] == "All done"
    assert fake_panel.tiles[1]["value"] == "All done"


async def test_ticking_an_item_that_is_not_shown_does_nothing(hass, fake_panel):
    todo = await open_list(hass, fake_panel, ["Milk"])

    await fake_panel.detail_action("tick", index=3)
    await fake_panel.detail_action("tick", index=-1)

    assert todo.update_calls == []


async def test_ticking_without_an_index_does_nothing(hass, fake_panel):
    todo = await open_list(hass, fake_panel, ["Milk"])

    await fake_panel.detail_action("tick")  # no index
    await fake_panel.detail_action("tick", index="x")  # not a number

    assert todo.update_calls == []


async def test_a_refused_tick_leaves_the_list_as_it_was(hass, fake_panel):
    todo = await open_list(hass, fake_panel, ["Milk", "Eggs"])
    todo.fail_updates = True

    await fake_panel.detail_action("tick", index=0)

    assert list(fake_panel.detail["items"]) == ["Milk", "Eggs"]


async def test_an_item_added_elsewhere_appears_on_the_tile_and_in_the_view(hass, fake_panel):
    todo = await open_list(hass, fake_panel, ["Milk"])

    todo.add("Butter")  # by voice, the Home Assistant app, anywhere
    await hass.async_block_till_done(wait_background_tasks=True)

    assert list(fake_panel.detail["items"]) == ["Milk", "Butter"]
    assert fake_panel.detail["status"] == "2 to do"
    assert fake_panel.tiles[1]["value"] == "Milk\nButter"


async def test_the_list_tile_follows_changes_on_the_dashboard(hass, fake_panel):
    todo = await show_list(hass, fake_panel, ["Milk"])

    todo.add("Butter")
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.tiles[1]["value"] == "Milk\nButter"


async def test_the_list_view_closed_by_a_way_back(hass, fake_panel):
    await open_list(hass, fake_panel, ["Milk"])

    await fake_panel.detail_action("back")

    assert fake_panel.detail["kind"] == ""


async def test_a_list_that_goes_unavailable_in_the_view_shows_unavailable(hass, fake_panel):
    await open_list(hass, fake_panel, ["Milk"])

    hass.states.async_set(LIST, "unavailable", ATTRS)
    await hass.async_block_till_done(wait_background_tasks=True)

    d = fake_panel.detail
    assert d["status"] == "Unavailable"
    assert list(d["items"]) == []
