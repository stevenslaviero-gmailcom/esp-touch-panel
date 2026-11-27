# 01: Walking skeleton: one toggle Tile end to end

**What to build:** A Panel that shows one toggle Tile for a Home Assistant light. Tapping the Tile toggles the light, and changing the light elsewhere changes the Tile's colour. This ticket creates the integration skeleton (the Panel registered as a device), the fake-Panel test seam, and the firmware's generic Tile renderer, following ADR 0001 (the integration pushes state; the Panel never knows entity IDs). The prototype's message shape applies: a Tile update carries index, label, value text, an on/off flag and a sequence number that the Panel acks; taps return as an event carrying the Tile number. Do not name an action input `on` (YAML reads it as true).

**Blocked by:** None (can start immediately)

**Status:** done

- [x] The integration is installable, and adding a Panel creates a device entry for it
- [x] The integration tests run against a fake Panel with no hardware, and cover: a Tile push for a given entity state, a tap producing the toggle service call, an entity change producing a new push, and the full state resent on every (re)connect
- [x] On the real Panel, one Tile shows the light's state with an on/off colour change, and tapping it toggles the light
- [x] Changing the light from Home Assistant updates the Tile
- [x] After resetting the Panel, the Tile reappears with the correct state without any manual step
- [x] The firmware config validates; the owner reports an on-device log confirming taps and pushes (see the testing workflow)

## Comments

- 2026-11-27: Verified on the Panel against Home Assistant 2026.11.3 (ESPHome 2026.11.1): Tile shows the light, tap toggles it, an HA change updates the Tile, and after a reset the Tile reappears by itself about 4 s after connect.
- Finding: ESPHome drops a firmware event fired on connect (the client has not subscribed yet), and the actions exist in HA while the Panel is offline, so neither is a usable "Panel is ready" signal. The firmware now sends `needs_state` every 5 s until it has state, and the integration answers each with a full push. Later tickets should reuse this handshake.
- Not yet observed: that acks reach Home Assistant (the integration retries until acked, so a push can repeat up to 5 times; harmless). Check the Home Assistant log for "never acked" warnings during later work.
