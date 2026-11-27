# 01: Walking skeleton: one toggle Tile end to end

**What to build:** A Panel that shows one toggle Tile for a Home Assistant light. Tapping the Tile toggles the light, and changing the light elsewhere changes the Tile's colour. This ticket creates the integration skeleton (the Panel registered as a device), the fake-Panel test seam, and the firmware's generic Tile renderer, following ADR 0001 (the integration pushes state; the Panel never knows entity IDs). The prototype's message shape applies: a Tile update carries index, label, value text, an on/off flag and a sequence number that the Panel acks; taps return as an event carrying the Tile number. Do not name an action input `on` (YAML reads it as true).

**Blocked by:** None (can start immediately)

**Status:** ready-for-human (code done; awaiting on-device log, see docs/testing.md ticket 01 checklist)

- [ ] The integration is installable, and adding a Panel creates a device entry for it
- [ ] The integration tests run against a fake Panel with no hardware, and cover: a Tile push for a given entity state, a tap producing the toggle service call, an entity change producing a new push, and the full state resent on every (re)connect
- [ ] On the real Panel, one Tile shows the light's state with an on/off colour change, and tapping it toggles the light
- [ ] Changing the light from Home Assistant updates the Tile
- [ ] After resetting the Panel, the Tile reappears with the correct state without any manual step
- [ ] The firmware config validates; the owner reports an on-device log confirming taps and pushes (see the testing workflow)
