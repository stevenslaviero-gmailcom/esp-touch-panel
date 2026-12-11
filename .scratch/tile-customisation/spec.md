Status: ready-for-agent

# Tile customisation: Nickname, Tile icon, Tile colour

Vocabulary follows `GLOSSARY.md` (see **Tile**, **Nickname**, **Tile icon**, **Tile colour**, **Detail view**, **Timer tile**, **List tile**, **Dashboard**). The Dashboard and Tile model, and the integration-pushes-state-to-panel mechanism (ADR 0001), are not reopened here.

## Problem Statement

Every Tile on my Panel looks the same apart from its text. It shows the entity's own Home Assistant name, which is often long ("Living room ceiling light group") and gets cut off on a small Tile. It has no picture, so at a glance I read words instead of recognising a shape. And the only colour it ever has is amber when on, so I cannot tell my lights from my fans or my timer from my shopping list without reading. I cannot change any of this on the Panel without renaming the entity in Home Assistant, which would also change it everywhere else, including what Assist listens for.

## Solution

When I set up a Tile in the Panel's options I can also give it a Nickname, pick a Tile icon from a curated set, and pick a Tile colour from 16 named colours. All three are optional and are stored with the Dashboard, not on the entity, so nothing else in Home Assistant changes. The Panel then shows the Nickname instead of the entity's name (on the Tile and as the title of its Detail view), draws the chosen icon, and fills the Tile with the chosen colour: while on for a Tile that can be switched on (grey when off), always for a Tile that is never on. A Tile I do not customise keeps looking as it does today, plus a default icon.

## User Stories

1. As the owner, I want to give a Tile a Nickname, so that a long entity name fits on a small Tile.
2. As the owner, I want the Nickname to be optional, so that a Tile I leave alone keeps the entity's own name.
3. As the owner, I want the Nickname limited to about 12 characters, so that it always fits the Tile without being cut off.
4. As the owner, I want a Nickname I type that is too long to be refused with a clear message in the options form, so that I fix it rather than finding it silently cut.
5. As the owner, I want leading and trailing spaces in a Nickname ignored and an all-blank Nickname treated as none, so that a stray space never hides the entity's name.
6. As the owner, I want the Nickname shown on the Tile in place of the entity's name, so that the Tile reads the way I think of it.
7. As the owner, I want the Nickname used as the title of the Tile's Detail view, so that the Tile and its Detail view agree.
8. As the owner, I want the Nickname to be only a display name on the Panel, so that it never renames the entity or changes what Assist listens for (it is not an alias).
9. As the owner, I want to choose a Tile icon from a curated set of Home Assistant (Material Design) icons, so that I can recognise a Tile by its picture.
10. As the owner, I want the icon picker to show only icons the Panel can actually draw, so that I never choose one that comes out blank.
11. As the owner, I want a Tile with no chosen icon to use the entity's own Home Assistant icon when the Panel can draw it, so that existing icon choices carry over.
12. As the owner, I want a Tile with no chosen icon, and an entity icon the Panel cannot draw, to fall back to an icon for its kind (light, switch, fan, climate, media player, weather, sensor, scene, script, to-do list), so that every Tile has a picture.
13. As the owner, I want the Timer tile and the List tile to have sensible default icons, so that they are recognisable without my choosing one.
14. As the owner, I want the Tile icon to stay inside the Tile and clear of the Nickname and value text, so that nothing overlaps on any Layout, from a one-Cell Tile to a four-Cell Tile.
15. As the owner, I want to choose a Tile colour from 16 named colours, so that I can group and tell Tiles apart at a glance.
16. As the owner, I want the colour names shown in the options form, so that I choose by name rather than by a code.
17. As the owner, I want a coloured switchable Tile (light, switch, fan, input boolean, climate, media player) to be filled with its colour while on and grey while off, so that on and off stay obvious.
18. As the owner, I want a coloured never-on Tile (Timer tile, List tile, sensor, scene, script, weather) to be filled with its colour always, so that colour can label a Tile that has no on state.
19. As the owner, I want an uncoloured switchable Tile to stay amber while on, so that nothing changes until I choose a colour.
20. As the owner, I want an uncoloured never-on Tile to stay grey, so that nothing changes until I choose a colour.
21. As the owner, I want the text and icon on every colour to stay readable (light text on dark colours, dark text on light colours), so that no colour makes a Tile unreadable.
22. As the owner, I want an unavailable entity to show as off (grey) whatever its colour, so that a dead device does not look alive.
23. As the owner, I want to set Nickname, icon and colour on the same step where I choose the Tile's entity, so that setting up a Tile stays one place.
24. As the owner, I want my existing Tiles' Nicknames, icons and colours kept when I edit a Dashboard's other settings, so that renaming a Dashboard or changing its Room never wipes them.
25. As the owner, I want changing a Dashboard's Layout to keep customisation for the Tiles that still exist and drop it for Tiles that no longer do, so that nothing is attached to a Tile that is gone.
26. As the owner, I want changing the entity of a Tile to keep its Nickname, icon and colour, so that I can swap a bulb without redoing the look. (A Nickname I wrote for the old entity stays until I change it.)
27. As the owner, I want an empty Tile ("Not set") to stay plain and ignore any customisation, so that it never shows a stray icon or colour.
28. As the owner, I want making a Tile the Timer tile to keep my Nickname, icon and colour for it, so that the Timer tile can look the way I want.
29. As the owner, I want Dashboards saved before this feature to keep working with no Nickname, icon or colour and look as they do today (plus default icons), so that updating loses nothing.
30. As the owner, I want a Tile whose customisation is unset in some of the three parts to apply only the parts I set, so that I can give a Tile just a colour or just a Nickname.
31. As the owner, I want my customisation to appear on the Panel without a reflash and without a manual step after I save the options, so that tweaking is quick.
32. As the owner, I want my customisation to reappear after the Panel reboots or Home Assistant restarts, so that it is never lost.
33. As the owner, I want the Tile to change colour straight away when the entity turns on or off in Home Assistant, as it does today, so that customising does not slow the Tile down.
34. As the owner, I want the Detail view (climate, media player, weather, list) to open with the Nickname as its title, so that I know which Tile I opened.
35. As the owner, I want an entity with no friendly name to still show the entity id when there is no Nickname, as today, so that nothing is ever a blank Tile.
36. As the owner, I want a Nickname with accents or emoji-free punctuation to draw correctly, so that names like "Café" or "Tom's" work. (Characters the Panel's font cannot draw are replaced with a placeholder, not left blank.)
37. As the owner, I want the update to need both the integration and the firmware updated together and the versions to say so, so that I know to update both.
38. As a user, I want to tell Tiles apart from across the room by colour and picture, so that I can tap the right one without reading.
39. As a user, I want a Tile to look right on every Layout (single, big-left, stacked and so on), so that customisation does not break any arrangement.
40. As a developer, I want the curated icon set and the 16-colour table defined once, so that the options form, the pushed values and the firmware cannot drift apart.

## Implementation Decisions

- **Storage.** Customisation belongs to the Tile within its Dashboard, kept in the Panel's config entry options. Each Tile may carry an optional Nickname, an optional icon name and an optional colour name. Dashboards without these fields are valid and behave as today, so no migration of stored data is needed.
- **Tile list shape stays compatible.** The existing per-Tile entity list is unchanged so older stored options and everything that reads it still work; customisation is stored alongside it, one optional entry per Tile position.
- **Single source of truth for choices.** One definition of the curated icon set (Home Assistant `mdi:` names, with the kind-default and "entity's own icon if supported" fallback rules) and one definition of the 16 named colours (name to colour, plus which text colour is readable on it). The options form, validation and the pushed values all derive from these; the firmware's compiled glyph subset and colour table are generated from, or checked against, the same lists.
- **Options flow.** The Tiles step of the Dashboard editor gains, per Tile, a Nickname text field (about 12 characters, trimmed, blank means none), an icon picker restricted to the curated set, and a colour picker of the 16 names. All are optional. Existing behaviour of the Tiles step (entity pickers, Timer tile choice, validation errors) is unchanged. Nickname length is validated and refused with an error key shown in the form.
- **Push protocol.** The Tile push gains an icon and a colour. The Nickname needs no new field: when present it is sent as the Tile's label, replacing the entity's name; Detail views likewise receive it as their title. Icon and colour are always resolved by the integration (defaults and fallbacks applied there), so the firmware only draws what it is told and holds no entity-kind logic.
- **Colour semantics (from the glossary).** The integration decides what "switchable" and "never on" mean from the entity kind and sends the Tile's on/off state as today; the Panel fills with the colour when on and grey when off for a switchable Tile, and fills with the colour always for a never-on Tile. With no colour: amber when on, grey otherwise, exactly as now. Unavailable counts as off.
- **Never-on Tiles.** Timer tile, List tile, sensor, scene, script and weather Tiles are never on; climate and media player Tiles count as switchable (on when not off), as the current on/off rule already treats them.
- **Icon resolution order.** Chosen icon, else the entity's own `icon` attribute if it is in the curated set, else the default for the entity's kind; the Timer tile and an empty Tile have fixed handling (a default timer icon; no icon for "Not set").
- **Firmware.** The Tile gains an icon drawn from a Material Design icon font subset that includes exactly the curated set, and a background fill taken from the colour table. Label, value and icon layout must stay inside the Safe area and readable on every Layout and Tile size. Text colour follows the chosen colour's readable text colour. The curated set is kept small enough that the font subset does not threaten the already tight memory headroom (see the heap work around Tickets 12 and the PSRAM draw buffer).
- **Detail view title.** `set_detail` already carries a title; it takes the Nickname when set.
- **Versioning.** This changes the push protocol, so both parts get a MINOR bump in the same commit and the version floors are raised in the versions test; the commit message and the versioning doc note that the two must be updated together (an old firmware ignores or rejects the new fields; an old integration sends none, so Tiles look as before). Per the project rule, an on-device checklist section is added to the testing doc, naming the firmware and integration versions to install.
- **Documentation.** The glossary entries already exist (Nickname, Tile icon, Tile colour). The testing doc gains the on-device checklist for this feature, and the Dashboard setup description in the user-facing docs mentions the three new options.

## Testing Decisions

- **One seam, the existing one.** Tests go through the fake Panel and the options flow, as the existing tests do: they set up a config entry (or drive the options flow), connect the fake Panel, and assert only on what the integration pushes (`set_tile`, `set_detail`) and on what the options flow saves and refuses. They do not assert on internal helpers, storage layout or the icon and colour tables' internals beyond their externally visible effect.
- **What a good test looks like.** It describes a behaviour an owner would notice: "a Tile with a Nickname pushes the Nickname as its label", "a coloured light is pushed with its colour and on state", "an unknown entity icon falls back to the kind default", "a Dashboard saved before this feature pushes the same Tiles it did before, with default icons and no colour". One behaviour per test, named in plain words.
- **Modules covered.** The Tile push (label, icon, colour, on/off, for each kind of Tile including Timer tile, List tile and "Not set"), the Detail view title, the options flow Tiles step (saving the three fields, Nickname length and blank handling, picker restricted to the curated sets), changing Layout and changing a Tile's entity (customisation kept or dropped as specified), and loading options saved before this feature.
- **Prior art.** `test_toggle_tile`, `test_sensor_scene_tiles`, `test_timer_tile` and `test_list_tile` for Tile pushes per kind; `test_layouts` and `test_dashboards` for options-flow and Layout behaviour and the shared `setup_panel` style; `test_detail_view` for Detail view pushes; `test_versions` for the version floors.
- **Firmware drawing is not unit-tested here.** What the Panel draws (icon placement, fill colour, text readability on each colour, fit on every Layout) is verified on the device with a checklist in the testing doc, consistent with how other Tile rendering is verified.

## Out of Scope

- Free-form colours (an RGB or hex picker) and free-form icons; only the curated icon set and the 16 named colours.
- Customising the Dashboard bar, Status bar, Quick settings or Detail view contents beyond the Detail view title.
- Per-state icons (a different icon for on and off) or per-state colours.
- Customising a Tile from the Panel's own screen; all editing is in Home Assistant's options.
- Renaming the Home Assistant entity, or changing Assist aliases or exposure.
- Nickname translations or per-language names.
- Moving Tiles between Layouts or Dashboards beyond what the existing editor does.
- Any change to the Voice list or the List tile's behaviour.

## Further Notes

- The exact contents of the curated icon set and the 16 colour names are part of implementation, but should be fixed in one place early so the options form, the pushed values and the font subset agree. Prefer icons that cover the kinds of entity this Panel supports (lights, switches, fans, climate, media, weather, sensors, scenes, scripts, lists, timers) plus common rooms and devices.
- The Nickname limit is "about 12 characters" in the glossary; pick the exact limit when checking how many characters fit on a one-Cell Tile at the Tile font size, and use the same limit in validation.
- The Panel's internal RAM is tight (see ADR and heap work); check free internal heap after adding the icon font subset before calling the work done.
- Suggested breakdown into tickets: (1) Nickname end to end, including the Detail view title; (2) Tile colour end to end; (3) Tile icon end to end, including defaults and fallbacks. Each ends with its on-device checklist and "Verified on the device".
