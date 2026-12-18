Status: ready-for-agent

# Touch Panel Editor

Vocabulary follows `GLOSSARY.md` (see **Touch Panel Editor**, **Dashboard**, **Tile**, **Nickname**, **Tile icon**, **Tile colour**, **Layout**, **Room**, **Timer tile**, **Voice list**). Decisions follow ADR 0008 (Dashboards are edited in the Touch Panel Editor, not the options flow) and ADR 0007 (Voice list set through an alias), neither reopened here. Tickets 33 to 37 in `.scratch/tile-customisation/issues/` are the implementation slices of this spec; this spec is the whole picture they belong to.

## Problem Statement

I configure my Panel through Home Assistant's "Configure" dialog, which is a stack of full-width form rows. To set up one Tile I choose an entity, type a Nickname, then pick a colour and an icon by name from two long dropdowns, so I choose "Teal" or "mdi:lamp" by reading a list, not by seeing it. I cannot put a colour swatch next to the Nickname or look at a grid of the 16 colours and the curated icons, because a Home Assistant options form cannot draw that. Editing a Dashboard is also scattered across many dialog steps, and the settings that apply to the whole home (Weather, Room source, Voice list) are in the same maze. I want one place where I can see and change everything about the Panel.

## Solution

A "Touch Panel Editor" entry in the Home Assistant sidebar (admins only) opens one page where I edit everything about the Panel: my Dashboards (add, rename, Room, Layout, order, remove), their Tiles (entity, Nickname, Timer tile, icon, colour) and the settings for the whole home (Weather, Room source, Voice list). Each Tile shows a small colour swatch at the end of its Nickname line that opens a 4x4 grid of the 16 Tile colours, and an icon swatch that opens a grid of the curated icons. I choose by looking, and every colour and icon still shows its name on hover and beside the selected one. I save one Dashboard at a time; the Panel only changes after a successful save, and problems are shown next to the field that caused them. "Configure" no longer edits anything; it points me to the Editor. What I saved before still works unchanged.

## User Stories

1. As the owner, I want a Touch Panel Editor entry in the Home Assistant sidebar, so that I can find the one place to edit my Panel.
2. As the owner, I want the sidebar entry titled "Touch Panel Editor", so that I do not confuse it with the Panel device or Home Assistant's "Configure".
3. As a Home Assistant non-admin, I want the Editor hidden from me, so that I cannot change the Panel by accident.
4. As the owner, I want "Configure" to show only a line pointing to the Touch Panel Editor, so that I am never unsure where to edit.
5. As the owner, I want to see all my Dashboards listed in the Editor, so that I can choose one to edit.
6. As the owner, I want to open a Dashboard and see its Tiles laid out by its Layout, so that I edit what I will see on the Panel.
7. As the owner, I want to choose the entity of each Tile, so that the Tile controls what I mean it to.
8. As the owner, I want to set the Nickname of a Tile, so that a long entity name fits.
9. As the owner, I want the Nickname limit sent from the integration and shown while I type, so that I know the limit before I hit it.
10. As the owner, I want to make a Tile the Timer tile, so that the Panel can show my timers.
11. As the owner, I want an empty Tile ("Not set") to stay plain, so that it shows no stray icon or colour.
12. As the owner, I want a small colour swatch at the end of the Nickname line, so that I see a Tile's colour while I edit it.
13. As the owner, I want clicking the swatch to open a 4x4 grid of the 16 Tile colours, so that I choose by looking.
14. As the owner, I want hovering a colour to show its exact name, so that I can tell similar colours apart.
15. As the owner, I want the selected colour's name shown beside the swatch, so that colour alone is not the only cue.
16. As a keyboard or screen-reader user, I want every colour to have an accessible label and the grid to work from the keyboard, so that I can choose without a mouse.
17. As the owner, I want a "Clear" option on the colour, so that a Tile returns to its default look and the stored options no longer hold a colour.
18. As the owner, I want an icon swatch that opens a grid of the curated icons drawn by Home Assistant's own icon element, so that I see the actual icon.
19. As the owner, I want only icons the Panel can draw offered, so that I never choose one that comes out blank.
20. As the owner, I want hovering an icon to show its exact name and the selected icon's name shown, so that I know what I chose.
21. As the owner, I want a "Clear" option on the icon, so that the Tile returns to the entity's own icon if the Panel can draw it, else the default icon for its kind.
22. As a keyboard or screen-reader user, I want the icon grid to be operable and labelled the same way as the colour grid, so that both pickers behave alike.
23. As the owner, I want an explicit Save for each Dashboard, so that nothing reaches the Panel while I am half way through.
24. As the owner, I want an unsaved-changes cue on a Dashboard, so that I do not leave and lose edits unknowingly.
25. As the owner, I want a Dashboard that fails validation to stay unsaved with the reason shown against the field, so that I can fix exactly that.
26. As the owner, I want the Panel to receive a Dashboard only after a successful save, so that a refused save never changes what the Panel shows.
27. As the owner, I want the same refusals as today (Nickname too long, icon outside the set, unknown colour, an invalid Layout, a clash), so that the Editor is no looser than the form it replaces.
28. As the owner, I want to add a Dashboard, so that I can have a page for another room or purpose.
29. As the owner, I want to rename a Dashboard, so that its name says what it is.
30. As the owner, I want to set the Room of a Dashboard, so that the Panel can show it when I am in that Room.
31. As the owner, I want to change the Layout of a Dashboard and keep the Nickname, icon and colour of Tiles that still exist, so that a rearrangement does not wipe my work.
32. As the owner, I want a Layout change to drop customisation only for Tiles that no longer exist, so that nothing stays attached to a gone Tile.
33. As the owner, I want to reorder Dashboards with up and down buttons, so that the order on the Panel is the one I choose.
34. As the owner, I want to remove a Dashboard after a confirm step, so that I cannot delete one by a stray click.
35. As the owner, I want the Home dashboard to be impossible to remove, so that the Panel always has one.
36. As the owner, I want Weather, Room source and Voice list in a Settings section of the Editor, so that settings for the whole home are in the same page.
37. As the owner, I want Home Assistant's entity picker for choosing those entities, so that choosing feels like the rest of Home Assistant.
38. As the owner, I want the Voice list to keep refusing a clash and naming the entity in the way (ADR 0007), so that the Editor never silently takes over another entity's alias.
39. As the owner, I want my existing Dashboards, Tiles, Nicknames, icons and colours to load exactly as stored, so that updating loses nothing and needs no migration.
40. As the owner, I want a cleared colour or icon to be absent from the stored options, so that "default" means nothing is stored.
41. As the owner, I want the Editor to work on a phone as well as in a desktop browser, so that I can tweak while standing next to the Panel.
42. As the owner, I want a change saved in the Editor to appear on the Panel without a reflash or any manual step, so that tweaking is quick.
43. As the owner, I want my saved changes to survive a Panel reboot or Home Assistant restart, so that nothing is lost.
44. As the owner, I want the 16 colours, the curated icons and the Nickname limit defined once in the integration, so that the Editor, the pushed values and the firmware cannot drift apart.
45. As a developer, I want the Editor's rules (limits, Layout validity, clash refusals) to stay in Python behind the websocket commands, so that they are tested without a browser.
46. As a developer, I want the JavaScript to be one plain file with no build step and no Node tooling, so that the repository stays simple to maintain.
47. As a developer, I want the old options-flow editing steps removed as each part moves into the Editor, so that there are never two places to edit the same thing.

## Implementation Decisions

- **Touch Panel Editor.** A sidebar page registered by the integration, admin only, titled "Touch Panel Editor". It is a single-file JavaScript custom element served by the integration, with no build step. Vocabulary: always "Touch Panel Editor"; never "custom panel", "config panel" or "options flow" for it.
- **Websocket API.** The integration gains a small websocket API that the Editor uses to: list Dashboards with their Tiles; return the choices the form needs (the 16 colours with names and values, the curated icon names, the Nickname limit, Layouts, Rooms); save one Dashboard; add, rename, set Room, change Layout, reorder and remove Dashboards; and read and save the global settings (Weather, Room source, Voice list). Every write command validates with the same `layout.validate*` rules used today and returns errors keyed to the field so the Editor can show them inline.
- **Stored options unchanged.** `dashboards` and `tile_options` keep their shape; colour and icon are stored as names; absent means the default; "Clear" removes the key. No migration. The firmware and the push protocol are untouched, so firmware is not bumped by this work.
- **Save and apply.** Each Dashboard is saved explicitly. The Panel receives the Dashboard only after a successful save, through the existing push path (ADR 0001).
- **Single source of values.** The colour table, icon set and Nickname limit are sent to the Editor from Python; the JavaScript holds no copy. Icons are drawn with Home Assistant's `ha-icon` from their `mdi:` names; entities are chosen with `ha-entity-picker`.
- **Pickers.** Colour: a swatch at the end of the Nickname line opens a 4x4 grid; icon: a swatch showing the current icon opens a grid of the curated set. Both: name as hover text and accessible label, selected name visible, keyboard operable, "Clear".
- **Dashboard management.** Add, rename, Room, Layout (keeps Tiles that remain, drops the rest, as today), reorder with up/down, remove with a confirm step; the Home dashboard cannot be removed.
- **Settings.** Weather, Room source and Voice list move to a Settings section, reusing the existing Voice list logic and its alias refusal rules unchanged.
- **Options flow.** Its editing steps are removed as the Editor takes them over (Tiles with ticket 33, Dashboards with ticket 36, settings with ticket 37); "Configure" ends up showing only a pointer to the Editor.
- **Delivery order.** Ticket 33 builds the shell, websocket API and Tile editing (colour and icon stay as dropdowns there). Tickets 34 and 35 add the colour and icon grids. Tickets 36 and 37 add Dashboard management and settings. Each bumps the integration MINOR, raises the floor in the versions test, notes it in the versioning doc, and adds an on-device checklist in the testing doc.
- **Documentation.** `docs/tile-options.md` is updated for the grids; `docs/testing.md` gets a checklist per ticket; the glossary already defines the Touch Panel Editor.

## Testing Decisions

- **One seam:** the integration's websocket commands, observed through the stored options and what the fake Panel receives. A good test drives a command as the Editor would and asserts external behaviour only: the stored options, the error returned for a refusal, and the pushes the Panel receives (or does not receive). It never inspects module internals or the JavaScript.
- **Modules tested:** the websocket commands for Tiles (set, change, clear colour and icon, unknown colour and out-of-set icon refused, Nickname limit and trimming), Dashboards (add, rename, Room, Layout change keeping remaining Tiles, reorder, remove with the Home dashboard refused), and settings (Weather, Room source, Voice list including clash refusals); plus that a refused save pushes nothing and a successful save does.
- **Prior art:** the existing tests for Nickname, Tile colour, Tile icon, Dashboards, Rooms and the Voice list (`tests/test_nickname.py`, `test_tile_colour.py`, `test_tile_icon.py`, `test_dashboards.py`, `test_rooms.py`, `test_voice_list.py`) and the fake Panel in `tests/conftest.py`. Those that go through the options flow are rewritten to go through the websocket commands, one behaviour per test.
- **Frontend:** no automated JavaScript tests (ADR 0008). It is thin, and is checked by the browser and phone checklists in `docs/testing.md`, then "Verified on the device".

## Out of Scope

- Free-form colours or icons beyond the 16 colours and the curated icon set.
- Home Assistant's own colour picker (tried and rolled back).
- Editing a Tile from the Panel's own screen.
- Drag-and-drop reordering (up and down buttons only).
- Any firmware or push-protocol change.
- Editing anything on the device itself (Wake word, brightness and similar stay on the Panel).
- A JavaScript build step, bundler, or automated frontend test tooling.
- Migrating stored options (none is needed).

## Further Notes

- Origin: the visual colour and icon picker follow-up raised while testing ticket 31, grilled on 2026-12-16; see `.scratch/tile-customisation/notes-pickers-followup.md`.
- Ticket 38 under `esp-touch-panel` (wider timer vocabulary) is unrelated.
- Integration versions: currently 0.23.0; each slice is a MINOR bump.
