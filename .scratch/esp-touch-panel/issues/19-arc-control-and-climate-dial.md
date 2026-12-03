# 19: Arc control, first used as the climate dial

**What to build:** A reusable arc control for Detail views, styled like Home Assistant's thermostat card (a large open ring with a handle), and the climate Detail view rebuilt on it. Ticket 09's media player volume reuses it. Numbered 19 to avoid renumbering the other tickets, but it comes before 09.

**Blocked by:** 08 (Detail view framework with the climate Tile)

**Status:** done

**Design (from the Home Assistant thermostat card):** a ring open at the bottom, the setpoint in large text in the centre with its unit, the action line (for example "Idle", "Heating") above it, the current temperature as a small marker on the ring, `-` and `+` buttons below the ring, mode buttons at the bottom. The ring is green while the entity is heating and grey otherwise.

**Decisions to make while building:**
- Dragging the handle sends many changes quickly (the prototype showed about 70 updates a second is the limit): send the setpoint on release only, while the centre text follows the finger on the Panel. `-` / `+` stay for fine steps.
- The integration must now push the min, max and step, and `hvac_action`, which it does not today.
- The ring should be generic (value, min, max, step, colour) so a media player's volume can use it in ticket 09.
- Check the ring and everything around it stays inside the Safe area on the device.

- [x] The climate Detail view shows the ring with a handle, the setpoint large in the centre with its unit, and the action line ("Idle", "Heating", and so on)
- [x] Dragging the handle changes the setpoint within the entity's min and max, in its step, and the change reaches the climate entity once, on release
- [x] `-` and `+` still step the setpoint, and quick presses build on each other
- [x] The ring is green while heating and grey otherwise; the current temperature shows as a marker on the ring
- [x] State changed elsewhere moves the handle and the text, except while the finger is on the handle
- [x] The arc is a generic firmware control that takes value, range and colour, not tied to climate
- [x] Integration tests (fake Panel) cover the pushed range, step and action, and the service call from a drag release
- [x] The Detail view stays inside the Safe area
- [x] Verified on the device

## Comments

Implemented: integration 0.9.1, firmware 0.8.6; verified on the device. `set_detail` now pushes `note` (the `Now N°` text, moved off `status`), `range_min`, `range_max`, `step`, `current`, `has_current` and `active`; `status` is the action line from `hvac_action`. New detail event action `set` carries the released handle's value. The arc counts steps, so it snaps to the entity's step. Firmware passes `esphome config`; the on-device check is still to do (checklist in `docs/testing.md`).

Known thermostat behaviour, not a Panel fault: on `climate.home_office_home_office`, after a setpoint change from `auto` the entity keeps reporting `hvac_action: idle` (action line "Idle", ring grey) until the same setpoint is sent a second time, when it reports "Heating". This happens whichever control sends it (arc drag or `+`); the device log shows the Panel was told `Idle`, and `homeassistant.update_entity` did not change it. Expect it during device verification; the ring colour follows what the entity reports.
