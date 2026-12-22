"""Fixtures: a fake Panel that speaks the same contract as the real firmware.

Seam: the integration is observed only through what it pushes to the
Panel (ESPHome user-defined action calls) and what it does after Panel events
(service calls). Events are what the firmware fires via `homeassistant.event`.
"""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant, ServiceCall

NODE = "esp_touch_panel"  # ESPHome node name with dashes as underscores


class FakePanel:
    """Stands in for the Panel as seen from Home Assistant."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.tile_pushes: list[dict] = []
        self.layout_pushes: list[dict] = []
        self.status_pushes: list[dict] = []
        self.dashboard_pushes: list[dict] = []
        self.detail_pushes: list[dict] = []
        self.timer_tile_pushes: list[dict] = []
        self.ignore_next_pushes = 0  # simulate pushes the Panel is not yet ready for
        self.connected = False

    @property
    def layout(self) -> list[tuple[int, int, int, int]]:
        """The Cell rectangles (col, row, cols, rows) of the last pushed Layout."""
        flat = self.layout_pushes[-1]["rects"]
        return [tuple(flat[i : i + 4]) for i in range(0, len(flat), 4)]

    @property
    def dashboards(self) -> dict:
        """The last pushed Dashboard list: {"names": [...], "current": index}."""
        push = self.dashboard_pushes[-1]
        return {"names": list(push["names"]), "current": push["current"]}

    @property
    def pinned(self) -> bool:
        """Whether the last pushed Dashboard list says the current Dashboard is Pinned."""
        return bool(self.dashboard_pushes[-1]["pinned"])

    @property
    def timer_tile(self) -> int:
        """The Tile number the Panel was last told to fill with the timer countdowns; 0 for none."""
        return self.timer_tile_pushes[-1]["index"]

    @property
    def tiles(self) -> dict[int, dict]:
        """The latest push for each Tile number."""
        return {p["index"]: p for p in self.tile_pushes}

    async def _on_set_layout(self, call: ServiceCall) -> None:
        if self.ignore_next_pushes > 0:
            self.ignore_next_pushes -= 1
            return
        self.layout_pushes.append(dict(call.data))
        self.hass.bus.async_fire(
            "esphome.esp_touch_panel_ack", {"panel": NODE, "seq": str(call.data["seq"])}
        )

    async def _on_set_status(self, call: ServiceCall) -> None:
        if self.ignore_next_pushes > 0:
            self.ignore_next_pushes -= 1
            return
        self.status_pushes.append(dict(call.data))
        self.hass.bus.async_fire(
            "esphome.esp_touch_panel_ack", {"panel": NODE, "seq": str(call.data["seq"])}
        )

    async def _on_set_dashboards(self, call: ServiceCall) -> None:
        if self.ignore_next_pushes > 0:
            self.ignore_next_pushes -= 1
            return
        self.dashboard_pushes.append(dict(call.data))
        self.hass.bus.async_fire(
            "esphome.esp_touch_panel_ack", {"panel": NODE, "seq": str(call.data["seq"])}
        )

    async def _on_set_detail(self, call: ServiceCall) -> None:
        if self.ignore_next_pushes > 0:
            self.ignore_next_pushes -= 1
            return
        self.detail_pushes.append(dict(call.data))
        self.hass.bus.async_fire(
            "esphome.esp_touch_panel_ack", {"panel": NODE, "seq": str(call.data["seq"])}
        )

    async def _on_set_timer_tile(self, call: ServiceCall) -> None:
        if self.ignore_next_pushes > 0:
            self.ignore_next_pushes -= 1
            return
        self.timer_tile_pushes.append(dict(call.data))
        self.hass.bus.async_fire(
            "esphome.esp_touch_panel_ack", {"panel": NODE, "seq": str(call.data["seq"])}
        )

    async def _on_set_tile(self, call: ServiceCall) -> None:
        if self.ignore_next_pushes > 0:
            self.ignore_next_pushes -= 1
            return
        self.tile_pushes.append(dict(call.data))
        # The real Panel acks every push by sequence number.
        self.hass.bus.async_fire(
            "esphome.esp_touch_panel_ack", {"panel": NODE, "seq": str(call.data["seq"])}
        )

    async def connect(self, timer_tile: bool = True) -> None:
        """The Panel (re)connects: ESPHome registers its actions as services."""
        self.disconnect()
        self.connected = True
        self.hass.services.async_register(
            "esphome", f"{NODE}_set_tile", self._on_set_tile
        )
        self.hass.services.async_register(
            "esphome", f"{NODE}_set_layout", self._on_set_layout
        )
        self.hass.services.async_register(
            "esphome", f"{NODE}_set_status", self._on_set_status
        )
        self.hass.services.async_register(
            "esphome", f"{NODE}_set_dashboards", self._on_set_dashboards
        )
        self.hass.services.async_register("esphome", f"{NODE}_set_detail", self._on_set_detail)
        if timer_tile:
            self.hass.services.async_register("esphome", f"{NODE}_set_timer_tile", self._on_set_timer_tile)
        await self.hass.async_block_till_done()

    async def connect_old_firmware(self) -> None:
        """Connect a Panel whose firmware predates set_status (only set_tile and set_layout)."""
        self.disconnect()
        self.connected = True
        self.hass.services.async_register("esphome", f"{NODE}_set_tile", self._on_set_tile)
        self.hass.services.async_register("esphome", f"{NODE}_set_layout", self._on_set_layout)
        await self.hass.async_block_till_done(wait_background_tasks=True)

    async def connect_without_timer_tile(self) -> None:
        """Connect a Panel whose firmware has everything but set_timer_tile (before the Timer tile)."""
        await self.connect(timer_tile=False)

    async def ask_for_state(self) -> None:
        """A Panel with no Tile state announces it, repeatedly, until it gets some."""
        self.hass.bus.async_fire("esphome.esp_touch_panel_needs_state", {"panel": NODE})
        await self.hass.async_block_till_done(wait_background_tasks=True)

    def disconnect(self) -> None:
        if self.connected:
            self.hass.services.async_remove("esphome", f"{NODE}_set_tile")
            self.hass.services.async_remove("esphome", f"{NODE}_set_layout")
            self.hass.services.async_remove("esphome", f"{NODE}_set_status")
            self.hass.services.async_remove("esphome", f"{NODE}_set_dashboards")
            self.hass.services.async_remove("esphome", f"{NODE}_set_detail")
            self.hass.services.async_remove("esphome", f"{NODE}_set_timer_tile")  # a no-op if never registered
            self.connected = False

    async def tap(self, tile: int, dashboard: int | None = None) -> None:
        """Tap a Tile; like the firmware, report which Dashboard the Panel was showing."""
        if dashboard is None:
            dashboard = self.dashboards["current"] if self.dashboard_pushes else 0
        self.hass.bus.async_fire(
            "esphome.esp_touch_panel_tap",
            {"panel": NODE, "tile": str(tile), "dashboard": str(dashboard)},
        )
        await self.hass.async_block_till_done()

    @property
    def detail(self) -> dict:
        """The last pushed Detail view; its `kind` is empty when the Panel shows the Dashboard."""
        return self.detail_pushes[-1]

    async def detail_action(
        self, action: str, index: int | None = None, value: str | None = None
    ) -> None:
        """The user touches a control in the Detail view: back, up, down, mode `index`,
        `set` (the arc handle released at `value`) or `seek` (the track bar released at `value` seconds)."""
        data = {"panel": NODE, "action": action}
        if index is not None:
            data["index"] = str(index)
        if value is not None:
            data["value"] = value
        self.hass.bus.async_fire("esphome.esp_touch_panel_detail", data)
        await self.hass.async_block_till_done(wait_background_tasks=True)

    async def touch(self) -> None:
        """The screen is touched anywhere (the firmware reports this, at most about once a second)."""
        self.hass.bus.async_fire("esphome.esp_touch_panel_touch", {"panel": NODE})
        await self.hass.async_block_till_done(wait_background_tasks=True)

    async def pin(self) -> None:
        """The user taps the pin icon; each tap toggles."""
        self.hass.bus.async_fire("esphome.esp_touch_panel_pin", {"panel": NODE})
        await self.hass.async_block_till_done(wait_background_tasks=True)

    async def swipe(self, direction: str) -> None:
        """The user swipes the screen: "left" goes to the next Dashboard, "right" the previous."""
        self.hass.bus.async_fire(
            "esphome.esp_touch_panel_swipe", {"panel": NODE, "direction": direction}
        )
        await self.hass.async_block_till_done(wait_background_tasks=True)


@pytest.fixture(autouse=True)
def _enable_custom_integrations(enable_custom_integrations):
    return


@pytest.fixture
def fake_panel(hass: HomeAssistant) -> FakePanel:
    return FakePanel(hass)


@pytest.fixture(autouse=True)
def _own_config_folder(hass: HomeAssistant, tmp_path) -> None:
    """Each test gets its own config folder, so installed sentence files never leak between tests."""
    hass.config.config_dir = str(tmp_path)
