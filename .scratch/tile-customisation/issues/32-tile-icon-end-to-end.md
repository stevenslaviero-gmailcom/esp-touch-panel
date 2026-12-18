# 32: Tile icon end to end

**What to build:** Every Tile shows a Tile icon, and the owner can choose one from a curated set of Home Assistant (Material Design) icons in the Tiles step, which offers only icons the Panel can draw. With no chosen icon, the integration resolves: the entity's own `icon` attribute if it is in the curated set, else the default for the entity's kind (light, switch, fan, climate, media player, weather, sensor, scene, script, to-do list). The Timer tile and List tile have sensible defaults; "Not set" has no icon. The integration always resolves icon and sends it, so the firmware holds no entity-kind logic. The firmware draws icons from a Material Design icon font subset generated from (or checked against) the same single curated-set definition, laid out inside the Tile and clear of the Nickname and value text on every Layout and Tile size from one Cell to four. Prefer icons covering the supported entity kinds plus common rooms and devices, and keep the set small: check free internal heap after adding the subset (see the heap work in Ticket 12 and the PSRAM draw buffer) before calling this done. Dashboards saved before this feature get default icons.

**Blocked by:** 31: Tile colour end to end

**Status:** done

- [x] Curated icon set defined once, with kind-default and own-icon fallback rules; form, pushes and font subset all agree
- [x] Tiles step has an optional icon picker restricted to the curated set
- [x] A chosen icon is pushed; otherwise the entity's own icon if in the set; otherwise the kind default; an unknown entity icon falls back to the kind default
- [x] Timer tile and List tile have default icons; "Not set" Tile has none
- [x] Dashboards saved before this feature push the same Tiles with default icons and no colour
- [x] Tests go through the fake Panel and options flow, one behaviour per test
- [x] Both versions get a MINOR bump, floors raised in `tests/test_versions.py`, noted in `docs/versioning.md`
- [x] Free internal heap: the icon fonts (`mdi_tile` 56 px, `mdi_tile_big` 112 px at 2 bpp) are in flash, not internal RAM; the build reports RAM 46.4% and flash 35.0%. The owner accepted the result on the device without a separate heap reading.
- [x] "Ticket 32 checklist" added to `docs/testing.md` (versions to install; icon placement, no overlap with text on any Layout and Tile size); user docs describe all three options
- [x] Verified on the device (firmware 0.26.5, integration 0.23.0; icons larger and centred at a third of the height with the text at two thirds, text 18 px, a 112 px icon and 36 px text on the single Layout)

## Comments

- 2026-12-11: The owner wants a visual icon picker (a swatch at the end of the Nickname line opening a grid) instead of a dropdown. Not possible in the options form; see `notes-pickers-followup.md` (a follow-up ticket, likely a custom panel).
- 2026-12-16: Planned as ticket 35 (icon grid in the Touch Panel Editor), after ticket 33.
