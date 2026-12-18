# Tile options

Set in the **Touch Panel Editor** (sidebar, admins only; ticket 33): open a Dashboard, change its Tiles, press **Save**. (Before ticket 33 they were on the options flow's Tiles step, which is gone.) The colour and the icon are each chosen from a grid (see Colour and Icon). They belong to the Tile on its Dashboard, not to the entity, so nothing else in Home Assistant changes.

## Nickname

An optional name of up to 20 characters for a Tile. The Panel shows it instead of the entity's own name, on the Tile and as the title of its Detail view (and as the heading of the Timer tile).

- It only changes what the Panel shows. It does not rename the entity and it is not an Assist name: Assist still listens for the entity's own name and aliases.
- Spaces at either end are ignored; a blank box means no Nickname.
- A Nickname over 20 characters is refused in the form. One too wide for its Tile wraps onto a second line at a space (the box is one line, so there is no way to type a return).
- **Accented letters are not supported yet.** The Panel's Tile font only has plain ASCII (and the degree sign), so `é`, `ü`, `ñ`, emoji and the like show as `?` (`Café` shows `Caf?`). Anyone who needs them (French, Spanish, German and so on) needs a Tile font with the Latin-1 letters added in the firmware; the cost is a few tens of KB of flash and a changed look to check on the device. Not done: use unaccented spellings for now. This also applies to entity names and Detail view titles the Panel draws.
- It stays when you change the Dashboard's name or Room, change the Tile's entity, or make the Tile the Timer tile. Changing the Layout keeps the Nicknames of Tiles that still exist and drops those of Tiles that no longer do. A Tile left empty ("Not set") shows no Nickname.
- Update the integration and the firmware together (see `docs/versioning.md`).

## Colour

An optional colour for a Tile, one of 16 named colours (red, orange, yellow, lime, green, mint, teal, cyan, sky, blue, indigo, purple, pink, magenta, brown, white). In the Editor a small swatch at the end of the Nickname line shows the Tile's colour (hatched when it has none) and opens a 4x4 grid of the 16 colours. Hovering a colour shows its name, the swatch's hover text and accessible label give the selected colour's name, and the grid works from the keyboard (arrow keys move, Enter or Space chooses, Escape closes). **Clear** removes the colour: the key is absent from the stored options. The names and values are sent by the integration (`colours.py`); the page holds no copy.

- A Tile you can switch on (light, switch, fan, input boolean, climate, media player) is filled with the colour while on and grey while off.
- A Tile that is never on (Timer tile, List tile, sensor, scene, script, weather) is filled with the colour always.
- Without a colour nothing changes: a switchable Tile is amber while on, any other Tile is grey.
- An unavailable entity shows as off (grey) whatever its colour.
- The text on a colour is light on the dark colours and dark on the light ones, so it stays readable. A colour alone (no Nickname) works, and so does a Nickname alone.
- It is kept and dropped like the Nickname: kept when the Dashboard is renamed, the Tile's entity changes or the Tile becomes the Timer tile; Layout changes keep it for Tiles that remain; a "Not set" Tile has none.
- The 16 colours are defined once, in `custom_components/esp_touch_panel/colours.py`; the firmware's copy (`firmware/components/panel_text/tile_colours.h`) is checked against it by the tests.
- Update the integration and the firmware together (see `docs/versioning.md`).

## Icon

An optional icon for a Tile, one of a curated set of 39 Home Assistant (Material Design) icons the Panel can draw: lights and lamps, switch and plug, fan, thermostat, radiator, air conditioner, humidity, gauge, speaker, music, television, computer, weather, sensor (eye), scene, script, timer, list, home, rooms (living room, bedroom, kitchen, bathroom), door, garage, lock, window, blinds, garden, washing machine, robot vacuum and coffee maker. In the Editor a second swatch beside the colour swatch (hatched when the Tile has no icon) opens a grid of the icons, drawn with Home Assistant's `ha-icon` from the `mdi:` names the integration sends (`icons.py`; the page holds no copy). Hovering an icon shows its exact name, the selected icon's name is the swatch's hover text, and the grid works from the keyboard (arrow keys move, Enter or Space chooses, Escape closes). **Clear** removes the icon: the key is absent from the stored options. Only these icons can be chosen; any other is refused.

- With no icon chosen, the Tile shows the entity's own Home Assistant icon if it is in the set (`mdi:floor-lamp` shows the floor lamp). Otherwise it shows the default for its kind: light bulb, switch, fan, thermostat (climate), speaker (media player), weather, eye (sensor), palette (scene), script, list (to-do list). The Timer tile defaults to a timer. A "Not set" Tile has no icon.
- An entity icon the Panel cannot draw (another icon set, or one outside the set) falls back to the kind default.
- The icon is large (56 px) and sits centred a third of the way down the Tile, with the text centred two thirds down, (on the single Layout's one big Tile, twice the size: 112 px icon, 36 px text), in the Tile's text colour, so it stays readable on every colour. It is kept and dropped like the Nickname and colour: kept when the Dashboard is renamed, the Tile's entity changes or the Tile becomes the Timer tile; Layout changes keep it for Tiles that remain.
- A Dashboard saved before this feature shows the default icons and nothing else changes.
- The icons are defined once, in `custom_components/esp_touch_panel/icons.py`; the firmware's name table (`firmware/components/panel_text/tile_icons.h`) and the `mdi_tile` font's glyphs in `firmware/esp_touch_panel.yaml` are checked against it by the tests. The font is in flash (about 0.4 KB a glyph at 28 px), not internal RAM.
- Update the integration and the firmware together (see `docs/versioning.md`).
