# Dashboards are edited in the Touch Panel Editor, not the options flow

Everything the owner configures (Dashboards, Tiles, Nickname, Tile icon, Tile colour, Weather, Room source, Voice list) is edited in one Home Assistant sidebar page, the Touch Panel Editor: a single-file JavaScript custom element served by the integration. It talks to the integration through websocket commands that validate with the same `layout.validate*` rules and write the same stored options as today. "Configure" no longer edits; it points to the Editor.

## Considered Options

- **Keep the options flow with named dropdowns**: no new code surface, but each field is a full-width row, so the approved layout (a colour swatch at the end of the Nickname line opening a 4x4 grid, and the same for icons) cannot be drawn.
- **Home Assistant's `color_rgb` selector**: built and rolled back; the owner does not want the Home Assistant colour picker, and it cannot be left empty.
- **A read-only preview of the colours and icons next to the dropdowns**: cheap, but the owner still chooses by name from a list.
- **Move only the Tiles step**: leaves two places to edit a Dashboard; the owner wants one.

## Consequences

- The integration gains a frontend and a websocket API, neither of which exists today. The frontend is plain JavaScript with no build step and no Node tooling.
- All rules (limits, Layout validity, clash refusals) stay in Python and are tested through the websocket commands with the fake Panel. The JavaScript is thin and is checked by browser checklists in `docs/testing.md`.
- The 16 colours, the icon names and the Nickname limit are sent to the Editor from Python, so there is no second copy in JavaScript. Icons are drawn with Home Assistant's `ha-icon` from the names.
- Stored options keep their shape (`dashboards`, `tile_options`; colour and icon as names, absent meaning the default), so there is no migration, "Clear" removes the key, and the firmware and push protocol are untouched.
- Each Dashboard is saved explicitly, and the Panel only receives it after a successful save.
- Every swatch and icon has its name as a hover text and an accessible label, the selected one shows its name, and the grids work from the keyboard.
- The options flow's editing steps are removed as the Editor takes them over (tickets 33, 36, 37), so the tests that go through the options flow are rewritten to go through the websocket commands.
