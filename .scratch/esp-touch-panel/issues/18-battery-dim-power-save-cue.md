# 18: Dim the screen after 60 seconds on battery, as a visible power-save cue

**What to build:** When the Panel is running on battery and has had no touch for 60 seconds, the screen dims to a low brightness. Touching the screen restores full brightness. The dim saves a little power and also tells the owner at a glance that the Panel is in power-save mode (the Wi-Fi power-save setting, ADR 0003, has no visible sign). Dimming is not sleep: the Panel stays awake and keeps updating Tiles while dimmed.

**Blocked by:** 05 (Battery indicator, for the on-battery vs charging state), 11 (Screen power and Quick settings, which owns the dim and wake mechanism)

**Status:** wontfix

**Open question:** ticket 11 and spec story 34 say dim after 30 seconds, with no battery condition. Decide how the two fit together before building. Options: (a) this ticket replaces the 30 second rule, so on battery it is 60 seconds and on USB power the screen never dims or dims later; (b) keep 30 seconds on battery as in story 34 and drop this ticket. Also decide the dim level and whether the screen should dim at all while charging.

- [ ] On battery, the screen dims 60 seconds after the last touch; a touch restores full brightness immediately
- [ ] The dim level is clearly lower but still readable, and the chosen level is recorded
- [ ] While charging, the behaviour follows the decision above and is stated in the spec
- [ ] Tiles keep updating while dimmed, and a tap on a dimmed screen both wakes it and is not lost or mis-sent (decide whether that first touch also acts on the Tile)
- [ ] Switching between battery and USB power while the screen is dimmed or bright applies the correct rule without waiting for a touch
- [ ] Verified on the device: the dim happens at about 60 seconds on battery, and a comparison of battery draw dimmed vs full brightness is noted

## Comments

- 2026-11-27: Dropped. Keep ticket 11's rule (dim after 30 seconds without touch, on any power source), which already serves as the visible sign that the Panel is saving power. No separate 60 second battery rule.
