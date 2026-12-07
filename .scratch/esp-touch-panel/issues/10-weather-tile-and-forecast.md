# 10: Weather Tile and forecast Detail view

**What to build:** A weather Tile shows current conditions and temperature and opens a Detail view with the forecast.

**Blocked by:** 03 (Status bar inside the Safe area), 08 (Detail view framework with the climate Tile)

**Status:** done

- [x] The Tile shows current conditions and temperature from a weather entity
- [x] Tapping opens a forecast Detail view with a way back
- [x] The Status bar weather and the Tile can use the same weather entity
- [x] Integration tests (fake Panel) cover the weather data pushed
- [x] Verified on the device

## Comments

Implemented: integration 0.13.0, firmware 0.15.0. `weather` is a Detail-view Tile domain (shows `Partly cloudy 12°`). The Detail view (kind `weather`) shows the condition and temperature, then up to five daily forecast lines pushed in a new `set_detail` field `forecast` (a push-protocol change: update both parts). The forecast comes from `weather.get_forecasts` (daily), falling back to the entity's `forecast` attribute, else no lines. The Status bar and the Tile read the same entity independently. Not compiled here (`esphome config` is valid). Remaining: "Verified on the device" via the Ticket 10 checklist in `docs/testing.md`.

Follow-up (integration 0.14.0, firmware 0.16.0): the weather view has a background per condition (sky gradient plus shapes drawn from LVGL objects, no images). `set_detail` gained `condition`. Mockup approved by the owner; sunny/partly cloudy skies lightened. Not compiled here (`esphome config` is valid).

Closed by the owner (2026-12-07): verified on the device (integration 0.14.0, firmware 0.16.0).
