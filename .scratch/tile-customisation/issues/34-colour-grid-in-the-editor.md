# 34: Colour grid in the Touch Panel Editor

**What to build:** In the Editor, each Tile has a small colour swatch at the end of the Nickname line. Clicking it opens a 4x4 grid of the 16 Tile colours. Hovering a colour shows its exact name, the selected colour shows its name beside the swatch, and the grid works from the keyboard. A "Clear" option removes a chosen colour and returns the Tile to its default. The colour names and values come from `colours.py` through a websocket command; the JavaScript holds no copy. The options flow's colour dropdown is gone (already absent once ticket 33 removed the Tiles step).

**Blocked by:** 33

**Status:** ready-for-agent

- [ ] Swatch opens a 4x4 grid of the 16 colours, values sent from Python
- [ ] Hover text and accessible label give each colour's name; selected colour's name is shown; keyboard operable
- [ ] Clear removes the colour (the key is absent in the stored options)
- [ ] Tests through the websocket commands (set, change, clear, unknown colour refused)
- [ ] Integration MINOR bump, floor raised, `docs/versioning.md`; `docs/tile-options.md` updated
- [ ] "Ticket 34 checklist" in `docs/testing.md`
- [ ] Verified on the device
