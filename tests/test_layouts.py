"""Seam 1: Layout presets and per-Tile entities, as seen by the Panel."""

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import DOMAIN

LAMPS = [f"light.lamp_{i}" for i in range(1, 5)]

# preset -> Cell rectangles (col, row, cols, rows) of each Tile, in Tile order
EXPECTED = {
    "four": [(0, 0, 1, 1), (1, 0, 1, 1), (0, 1, 1, 1), (1, 1, 1, 1)],
    "side_by_side": [(0, 0, 1, 2), (1, 0, 1, 2)],
    "stacked": [(0, 0, 2, 1), (0, 1, 2, 1)],
    "big_left": [(0, 0, 1, 2), (1, 0, 1, 1), (1, 1, 1, 1)],
    "big_right": [(0, 0, 1, 1), (0, 1, 1, 1), (1, 0, 1, 2)],
    "big_top": [(0, 0, 2, 1), (0, 1, 1, 1), (1, 1, 1, 1)],
    "big_bottom": [(0, 0, 1, 1), (1, 0, 1, 1), (0, 1, 2, 1)],
    "single": [(0, 0, 2, 2)],
}


async def setup_panel(hass: HomeAssistant, layout: str, tiles: list[str | None]):
    for entity in tiles:
        if entity:
            hass.states.async_set(entity, "off", {"friendly_name": entity})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ESP Touch Panel",
        data={"panel_name": "esp-touch-panel"},
        options={"layout": layout, "tiles": tiles},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


@pytest.mark.parametrize("layout", EXPECTED)
async def test_each_preset_pushes_its_cells_and_a_tile_per_cell_rectangle(
    hass, fake_panel, layout
):
    tiles = LAMPS[: len(EXPECTED[layout])]
    await setup_panel(hass, layout, tiles)
    await fake_panel.connect()

    assert fake_panel.layout == EXPECTED[layout]
    assert {i: t["label"] for i, t in fake_panel.tiles.items()} == {
        i + 1: lamp for i, lamp in enumerate(tiles)
    }


async def test_unset_tile_is_pushed_as_not_set(hass, fake_panel):
    await setup_panel(hass, "four", [LAMPS[0], None, None, None])
    await fake_panel.connect()

    assert fake_panel.tiles[1]["label"] == LAMPS[0]
    assert fake_panel.tiles[2]["label"] == "Not set"
    assert fake_panel.tiles[2]["is_on"] is False


async def test_tap_toggles_the_entity_of_the_tapped_tile(hass, fake_panel):
    from pytest_homeassistant_custom_component.common import async_mock_service

    calls = async_mock_service(hass, "light", "toggle")
    await setup_panel(hass, "stacked", LAMPS[:2])
    await fake_panel.connect()

    await fake_panel.tap(2)
    await fake_panel.tap(3)  # no such Tile in this Layout
    await fake_panel.tap(1)

    assert [c.data["entity_id"] for c in calls] == [LAMPS[1], LAMPS[0]]


async def test_tap_on_a_tile_with_no_entity_does_nothing(hass, fake_panel):
    from pytest_homeassistant_custom_component.common import async_mock_service

    calls = async_mock_service(hass, "light", "toggle")
    await setup_panel(hass, "four", [LAMPS[0], None, None, None])
    await fake_panel.connect()

    await fake_panel.tap(2)

    assert calls == []


async def test_entity_changes_update_every_tile(hass, fake_panel):
    await setup_panel(hass, "side_by_side", LAMPS[:2])
    await fake_panel.connect()

    hass.states.async_set(LAMPS[1], "on", {"friendly_name": LAMPS[1]})
    await hass.async_block_till_done()

    assert fake_panel.tiles[2]["is_on"] is True
    assert fake_panel.tiles[1]["is_on"] is False


async def test_editing_options_changes_the_panel_without_reconnect(hass, fake_panel):
    entry = await setup_panel(hass, "four", LAMPS)
    await fake_panel.connect()

    hass.config_entries.async_update_entry(
        entry, options={"layout": "single", "tiles": [LAMPS[2]]}
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    assert fake_panel.layout == EXPECTED["single"]
    assert fake_panel.tiles[1]["label"] == LAMPS[2]






def test_every_preset_covers_the_four_cells_exactly_once():
    from custom_components.esp_touch_panel.layout import PRESETS

    for name, rects in PRESETS.items():
        cells = [
            (c, r)
            for col, row, cols, rows in rects
            for c in range(col, col + cols)
            for r in range(row, row + rows)
        ]
        assert sorted(cells) == [(0, 0), (0, 1), (1, 0), (1, 1)], name


def test_an_entity_id_without_an_object_id_is_not_supported():
    from custom_components.esp_touch_panel.layout import entity_supported

    for bad in ("switch", "light", "switch.", ".kitchen", ""):
        assert not entity_supported(bad), bad
    assert entity_supported("switch.kitchen")
