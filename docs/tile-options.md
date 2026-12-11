# Tile options

Set under **Settings, Devices, ESP Touch Panel, Configure, Edit or rename a Dashboard**, on the Tiles step. They belong to the Tile on its Dashboard, not to the entity, so nothing else in Home Assistant changes.

## Nickname

An optional name of up to 20 characters for a Tile. The Panel shows it instead of the entity's own name, on the Tile and as the title of its Detail view (and as the heading of the Timer tile).

- It only changes what the Panel shows. It does not rename the entity and it is not an Assist name: Assist still listens for the entity's own name and aliases.
- Spaces at either end are ignored; a blank box means no Nickname.
- A Nickname over 20 characters is refused in the form. One too wide for its Tile wraps onto a second line at a space (the box is one line, so there is no way to type a return).
- **Accented letters are not supported yet.** The Panel's Tile font only has plain ASCII (and the degree sign), so `é`, `ü`, `ñ`, emoji and the like show as `?` (`Café` shows `Caf?`). Anyone who needs them (French, Spanish, German and so on) needs a Tile font with the Latin-1 letters added in the firmware; the cost is a few tens of KB of flash and a changed look to check on the device. Not done: use unaccented spellings for now. This also applies to entity names and Detail view titles the Panel draws.
- It stays when you change the Dashboard's name or Room, change the Tile's entity, or make the Tile the Timer tile. Changing the Layout keeps the Nicknames of Tiles that still exist and drops those of Tiles that no longer do. A Tile left empty ("Not set") shows no Nickname.
- Update the integration and the firmware together (see `docs/versioning.md`).

## Colour

An optional colour for a Tile, one of 16 named colours (red, orange, yellow, lime, green, mint, teal, cyan, sky, blue, indigo, purple, pink, magenta, brown, white). The form uses Home Assistant's colour picker (a swatch you click); whatever you pick is matched to the nearest of the 16 colours, and the saved colour is the one shown when you reopen the form. The picker cannot be emptied, so pick pure black (0, 0, 0) for no colour.

- A Tile you can switch on (light, switch, fan, input boolean, climate, media player) is filled with the colour while on and grey while off.
- A Tile that is never on (Timer tile, List tile, sensor, scene, script, weather) is filled with the colour always.
- Without a colour nothing changes: a switchable Tile is amber while on, any other Tile is grey.
- An unavailable entity shows as off (grey) whatever its colour.
- The text on a colour is light on the dark colours and dark on the light ones, so it stays readable. A colour alone (no Nickname) works, and so does a Nickname alone.
- It is kept and dropped like the Nickname: kept when the Dashboard is renamed, the Tile's entity changes or the Tile becomes the Timer tile; Layout changes keep it for Tiles that remain; a "Not set" Tile has none.
- The 16 colours are defined once, in `custom_components/esp_touch_panel/colours.py`; the firmware's copy (`firmware/components/panel_text/tile_colours.h`) is checked against it by the tests.
- Update the integration and the firmware together (see `docs/versioning.md`).
