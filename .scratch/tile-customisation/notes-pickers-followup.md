# Notes: visual colour picker and icon picker, for a follow-up ticket (not a ticket yet)

Raised while testing ticket 31 (Tile colour) on the device, integration 0.22.0 / firmware 0.25.0. Meant as input for `/grilling` and then a ticket (and probably a second one for the icon picker, ticket 32's form).

## What the owner wants

- In the Tiles step, per Tile: entity selector on top, then the Nickname, and **a small colour swatch (a square) at the end of the Nickname line**.
- Clicking the swatch opens **a 4×4 grid of the actual 16 colours** to pick from, instead of choosing a colour by its name in a dropdown.
- Probably the same for the **Tile icon** (ticket 32): a grid of the curated icons, not a list of names.
- A mock-up was shown in the session and the layout approved ("the layout is perfect").

## What ticket 31 shipped instead (so this is the baseline)

- A `Colour N (optional)` dropdown of 16 names (`SelectSelector`, translation key `tile_colour`), stored as the colour name in `tile_options` (`colour`). The 16 colours, with the readable text colour for each, are defined once in `custom_components/esp_touch_panel/colours.py` and copied in `firmware/components/panel_text/tile_colours.h` (a test keeps them equal).
- The colour field is its own full-width row under each Nickname.

## What was found about feasibility

- A Home Assistant options flow builds its form from a fixed set of selectors. Each field is its own full-width row; there is **no way to put two fields on one line, add a swatch, or draw a grid of colours** in a config or options flow. So the approved layout cannot be done in the options form.
- To get it, the Tiles editing would have to move out of the options flow into **a custom Home Assistant panel (a frontend written in JavaScript, served by the integration)** that reads and writes the same Dashboard options (`dashboards` / `tile_options` in the config entry options). That is a separate piece of work, bigger than a ticket-sized form change.
- Options tried or considered for the form itself:
  1. Dropdown with coloured square emoji in the labels: only about nine colours exist as emoji, so not all 16 can have an accurate square. Not built.
  2. Home Assistant's `color_rgb` selector (a real swatch and picker): **built and rolled back by the owner** ("I don't want to use the HA colour picker"). It took any RGB, which was snapped to the nearest of the 16; the picker cannot be left empty, so pure black meant none. Reason for the rollback was the owner's preference, not a bug.
  3. Keep the named dropdown (current).

## Questions for the grilling

- Is a custom panel really wanted, or is there a middle way (for example a read-only preview of the colours in the form description, or a docs page showing the 16 colours with their names)?
- Where would the panel live: a sidebar entry, a button from the integration's page, or replacing "Configure"? What happens to the existing options-flow steps (Dashboards, Room source, Voice list): do they stay in the options flow and only the Tiles step moves?
- Who writes the options: the panel through a websocket command of the integration (validated by the same `layout.validate*` rules), or by editing the config entry directly? The tests currently go through the options flow and the fake Panel; what is the new seam?
- Icon picker: same panel, and the same grid? Ticket 32 should not be built with a dropdown first if this is coming. Should ticket 32 wait, or ship a list and be replaced?
- The 16 colours, the curated icons and the Nickname limit are defined in the integration. The panel needs them too: serve them from Python (one source) rather than copying into JavaScript.
- Accessibility: names must still be shown (a tooltip or a label under the selected swatch) as colour alone is not enough.
- How to test it: unit tests for the websocket commands, and what for the frontend (nothing exists in this repo today)?
- Versioning: integration MINOR; the firmware is unaffected as the push protocol does not change.

## Related

- `.scratch/tile-customisation/spec.md` (Out of scope: free-form colours and icons; "Customising a Tile from the Panel's own screen"), tickets 31 and 32, `GLOSSARY.md` (Tile colour, Tile icon), `docs/tile-options.md`.

## Comments

- 2026-12-16: Grilled. Decisions are in ADR 0008 and tickets 33 to 37.
