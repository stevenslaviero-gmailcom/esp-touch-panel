# 34: Colour grid in the Touch Panel Editor

**What to build:** In the Editor, each Tile has a small colour swatch at the end of the Nickname line. Clicking it opens a 4x4 grid of the 16 Tile colours. Hovering a colour shows its exact name, the selected colour shows its name beside the swatch, and the grid works from the keyboard. A "Clear" option removes a chosen colour and returns the Tile to its default. The colour names and values come from `colours.py` through a websocket command; the JavaScript holds no copy. The options flow's colour dropdown is gone (already absent once ticket 33 removed the Tiles step).

**Blocked by:** 33

**Status:** done

- [x] Swatch opens a 4x4 grid of the 16 colours, values sent from Python
- [x] Hover text and accessible label give each colour's name; selected colour's name is shown; keyboard operable
- [x] Clear removes the colour (the key is absent in the stored options)
- [x] Tests through the websocket commands (set, change, clear, unknown colour refused)
- [x] Integration MINOR bump, floor raised, `docs/versioning.md`; `docs/tile-options.md` updated
- [x] "Ticket 34 checklist" in `docs/testing.md`
- [x] Verified on the device

## Comments

- 2026-12-16: Verified on the device with integration 0.25.1 (firmware 0.26.5, unchanged). 0.25.1 dropped the colour name written beside the swatch; the name stays as the swatch's hover text and accessible label.
