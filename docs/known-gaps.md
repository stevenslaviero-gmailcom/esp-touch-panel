# Known gaps in v1

Each of these was looked at and accepted for v1. None stops the Panel being used day to day.

| Gap | Why it is accepted |
|---|---|
| Accented letters (`é`, `ü`, `ñ`, emoji) in Tile text show as `?` | The Tile font only has plain ASCII and the degree sign. Adding Latin-1 costs a few tens of KB of flash and a changed look; use unaccented spellings. See `tile-options.md` |
| Pinned is not saved across a Home Assistant restart | The Panel falls back to following the Room; the owner pins again |
| Timers do not survive a Panel reboot or a Home Assistant restart | Home Assistant keeps timers in memory and the Panel keeps nothing. See `timers.md` |
| The 5 s Room switch can be fooled by Bermuda's area flapping | The Room comes from Bermuda; a wrong flap can switch the Dashboard for a moment |
| A live Screenshot view, or the Editor polling every 2 s, stalls the main loop for 400 to 1000 ms | It can delay the speaker and reset the wake word buffer while music starts; the Screenshot is a diagnostic, not a daily view |
| `Cannot receive audio, buffer is full` is logged on spoken replies | The replies play in full |
| `min_free_ever` in the `music:`, `chime:` and `set_layout` log lines includes PSRAM | A reading quirk of the log line; the `heap:` lines give the internal figure |
| Wi-Fi power saving stays at `light` (ADR 0003) | Battery drain between modes was not measured; taps and pushes feel quick |
