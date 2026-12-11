# 30: Nickname end to end

**What to build:** The owner can give a Tile a Nickname in the Dashboard editor's Tiles step, and the Panel shows it in place of the entity's name on the Tile and as the title of its Detail view. This ticket also lays the per-Tile customisation storage (kept in the config entry options, alongside the unchanged entity list) that the colour and icon tickets reuse. The Nickname is optional, trimmed, blank means none, and over-length is refused with an error shown in the form. It is only a display name: it never renames the entity or changes what Assist listens for. Dashboards saved before this feature behave exactly as today. Customisation survives editing a Dashboard's other settings, changing the entity of a Tile, and making a Tile the Timer tile; changing Layout keeps it for Tiles that still exist and drops it for Tiles that don't. A "Not set" Tile ignores it. An entity with no friendly name and no Nickname still shows its entity id. Pick the exact Nickname limit by checking how many characters fit a one-Cell Tile at the Tile font size, and use the same limit in validation. Characters the Panel's font cannot draw show a placeholder, not blank.

**Blocked by:** None (can start immediately)

**Status:** done

- [x] Tiles step has an optional Nickname field per Tile; value is trimmed and blank is stored as none
- [x] A Nickname over the limit is refused with an error key shown in the form
- [x] A Tile with a Nickname pushes it as its label (`set_tile`) and as the Detail view title (`set_detail`)
- [x] A Tile without one pushes the entity's name (or entity id) as before
- [x] Dashboards saved before this feature push the same Tiles as before
- [x] Nickname kept when other Dashboard settings change, when a Tile's entity changes, and when a Tile becomes the Timer tile; Layout change keeps it for surviving Tiles and drops it for removed ones
- [x] "Not set" Tile stays plain
- [x] Tests go through the fake Panel and options flow only, one behaviour per test, named in plain words
- [x] Customisation appears on the Panel with no reflash or manual step, and reappears after Panel reboot or Home Assistant restart
- [x] Both versions get a MINOR bump in the same commit, floors raised in `tests/test_versions.py`; commit message and `docs/versioning.md` note both must be updated together
- [x] "Ticket 30 checklist" added to `docs/testing.md` naming the firmware and integration versions to install; user docs mention the Nickname option
- [x] Verified on the device

## Comments

- 2026-12-11: Done. Implemented in integration 0.21.0 / firmware 0.24.0, then the limit went from 12 to 20 characters (integration 0.21.1), labels too wide for their Tile wrap at a space (firmware 0.24.1), and the `panel_text` id became `name_text` because ESPHome reserves `text` (firmware 0.24.2). Verified on the device with firmware 0.24.2 and integration 0.21.1 (owner). Heap from the Wi-Fi log: 99.3 KB free internal at 20 s, 60 s and 5 min (same as 0.23.6), lowest 72 KB at a 5 minute report, 79.8 KB at the voice stages; no restart. Accented letters are not drawn (shown as `?`): noted in `docs/tile-options.md`, a Latin-1 Tile font is left for later.
