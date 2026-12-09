# 24: Volume slider and icon ends in Quick settings

**What to build:** Quick settings gains a **Volume** slider, between the brightness slider and the Mic button (order: brightness, volume, Mic, Sleep). Both sliders drop the text label and carry an icon at each end. Brightness: an empty circle on the left (low) and a sun, a circle with rays, on the right (full). Volume: a small speaker with one wave on the left and a larger speaker with three waves on the right. The strip grows from about 240 to 310 px tall and stays inside the Safe area.

The slider sets the Panel's own music player volume only: the same 0 to 100% the player's Detail view shows (stretched over the speaker's audible range, so 0% is the quietest audible level, not silence). It is the speaker's overall level: the mixer passes the player's volume to the shared speaker, so the chime and spoken replies get quieter and louder with it (found on the device; a music-only level would need software gain on the music input, not done). It moves live as it is dragged, makes no sound of its own, shows the player's current level each time Quick settings opens, and follows changes made from the Detail view or Home Assistant while open. The player already keeps its volume across reboots, so nothing new is stored.

**Blocked by:** 11 (Quick settings), 22 (the Panel as a media player)

**Status:** done

- [x] Quick settings shows brightness, volume, Mic and Sleep in that order, with no text labels on the sliders
- [x] Brightness has an empty circle at the left end and a sun at the right; volume has a small one-wave speaker at the left and a larger three-wave speaker at the right
- [x] Dragging volume changes the music level live; it matches the Detail view's percentage and the Panel speaker entity in Home Assistant
- [x] The slider's position is right on opening, and follows a change made elsewhere while open
- [x] The chime and spoken replies follow the slider, as they share the speaker (accepted, found on the device)
- [x] The strip fits on screen and tapping the scrim still closes it
- [x] Verified on the device (checklist in `docs/testing.md`)

Versions: firmware MINOR bump to 0.20.0 (integration unchanged, 0.14.0), floor raised in `tests/test_versions.py`.

## Comments

Verified on the device (firmware 0.20.0, checklist in `docs/testing.md`). The volume is the speaker's overall level, so the chime and spoken replies follow it (accepted; a music-only level would need software gain on the music input).
