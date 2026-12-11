# 31: Tile colour end to end

**What to build:** The owner can pick a Tile colour from 16 named colours (names shown in the form) in the Tiles step, and the Panel fills the Tile with it. On a switchable Tile (light, switch, fan, input boolean, climate, media player) the colour fills while on and the Tile is grey when off. On a never-on Tile (Timer tile, List tile, sensor, scene, script, weather) it fills always. Without a colour, a switchable Tile is amber while on and a never-on Tile stays grey, as today. An unavailable entity shows as off whatever its colour. The 16 colours are defined once, with the readable text colour for each (light text on dark, dark on light), and the options form, validation, pushed values and firmware colour table all derive from or are checked against that one definition. The integration decides switchable vs never-on and sends on/off as today; the firmware only draws what it is told. Tiles still change colour immediately when the entity turns on or off. Text and icon stay readable on every colour and Layout; "Not set" ignores colour. Customisation is kept or dropped as in ticket 30.

**Blocked by:** 30: Nickname end to end

**Status:** done

- [x] Tiles step has an optional colour picker offering the 16 named colours
- [x] A coloured switchable Tile is pushed with its colour and on state; a coloured never-on Tile is pushed so it is always filled
- [x] Uncoloured Tiles push as before (amber on / grey)
- [x] Unavailable counts as off
- [x] Setting only a colour (no Nickname) works, and only the set parts apply
- [x] Dashboards saved before this feature push no colour
- [x] Single definition of the colour table shared by form, pushes and firmware
- [x] Tests go through the fake Panel and options flow, one behaviour per test
- [x] Both versions get a MINOR bump, floors raised in `tests/test_versions.py`, noted in `docs/versioning.md`
- [x] "Ticket 31 checklist" added to `docs/testing.md` (versions to install; fill, text readability on each colour, fit on every Layout and Tile size); user docs mention the colour option
- [x] Verified on the device

## Comments

- 2026-12-11: Implemented in integration 0.22.0 / firmware 0.25.0. `set_tile` gained `colour` (the name, "" for none) and `fill` (the integration's decision: on for a switchable Tile, always for a never-on one, never while unavailable); the 16-colour table is `colours.py`, copied in `tile_colours.h` and checked against it by `tests/test_tile_colour.py`. Waiting for "Verified on the device": see "Ticket 31 checklist" in `docs/testing.md`.

- 2026-12-11: The owner wants a visual colour picker (a swatch at the end of the Nickname line opening a grid) instead of a dropdown. Not possible in the options form; see `notes-pickers-followup.md` (a follow-up ticket, likely a custom panel).
- 2026-12-11: Done. Verified on the device with firmware 0.25.0 and integration 0.22.0 (owner): every checklist item passed. A visual swatch/grid picker is not possible in the options form; see `notes-pickers-followup.md`.
