# Tile options

Set under **Settings, Devices, ESP Touch Panel, Configure, Edit or rename a Dashboard**, on the Tiles step. They belong to the Tile on its Dashboard, not to the entity, so nothing else in Home Assistant changes.

## Nickname

An optional name of up to 20 characters for a Tile. The Panel shows it instead of the entity's own name, on the Tile and as the title of its Detail view (and as the heading of the Timer tile).

- It only changes what the Panel shows. It does not rename the entity and it is not an Assist name: Assist still listens for the entity's own name and aliases.
- Spaces at either end are ignored; a blank box means no Nickname.
- A Nickname over 20 characters is refused in the form. One too wide for its Tile wraps onto a second line at a space (the box is one line, so there is no way to type a return).
- A character the Panel's font cannot draw (an accented letter, an emoji) shows as `?`.
- It stays when you change the Dashboard's name or Room, change the Tile's entity, or make the Tile the Timer tile. Changing the Layout keeps the Nicknames of Tiles that still exist and drops those of Tiles that no longer do. A Tile left empty ("Not set") shows no Nickname.
- Update the integration and the firmware together (see `docs/versioning.md`).
