# 30: Nickname end to end

**What to build:** The owner can give a Tile a Nickname in the Dashboard editor's Tiles step, and the Panel shows it in place of the entity's name on the Tile and as the title of its Detail view. This ticket also lays the per-Tile customisation storage (kept in the config entry options, alongside the unchanged entity list) that the colour and icon tickets reuse. The Nickname is optional, trimmed, blank means none, and over-length is refused with an error shown in the form. It is only a display name: it never renames the entity or changes what Assist listens for. Dashboards saved before this feature behave exactly as today. Customisation survives editing a Dashboard's other settings, changing the entity of a Tile, and making a Tile the Timer tile; changing Layout keeps it for Tiles that still exist and drops it for Tiles that don't. A "Not set" Tile ignores it. An entity with no friendly name and no Nickname still shows its entity id. Pick the exact Nickname limit by checking how many characters fit a one-Cell Tile at the Tile font size, and use the same limit in validation. Characters the Panel's font cannot draw show a placeholder, not blank.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] Tiles step has an optional Nickname field per Tile; value is trimmed and blank is stored as none
- [ ] A Nickname over the limit is refused with an error key shown in the form
- [ ] A Tile with a Nickname pushes it as its label (`set_tile`) and as the Detail view title (`set_detail`)
- [ ] A Tile without one pushes the entity's name (or entity id) as before
- [ ] Dashboards saved before this feature push the same Tiles as before
- [ ] Nickname kept when other Dashboard settings change, when a Tile's entity changes, and when a Tile becomes the Timer tile; Layout change keeps it for surviving Tiles and drops it for removed ones
- [ ] "Not set" Tile stays plain
- [ ] Tests go through the fake Panel and options flow only, one behaviour per test, named in plain words
- [ ] Customisation appears on the Panel with no reflash or manual step, and reappears after Panel reboot or Home Assistant restart
- [ ] Both versions get a MINOR bump in the same commit, floors raised in `tests/test_versions.py`; commit message and `docs/versioning.md` note both must be updated together
- [ ] "Ticket 30 checklist" added to `docs/testing.md` naming the firmware and integration versions to install; user docs mention the Nickname option
- [ ] Verified on the device
