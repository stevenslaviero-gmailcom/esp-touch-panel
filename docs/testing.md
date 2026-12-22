# Testing and flashing

These checklists were written for an AI-assisted workflow: Claude edited the firmware and the integration, and the owner flashed the Panel, ran the checklist for the change and reported what they saw. Read "I" as that assistant and "you" as the person running the Panel. A different workflow works as well: the checklists are plain steps with expected results.

## Who does what

| Step | Where |
|---|---|
| Edit firmware, validate config (`esphome config`) | Your development machine (this repo) |
| Compile and first USB flash | A computer with USB access, or Home Assistant's ESPHome Device Builder (Chrome or Edge) |
| Later updates | Over Wi-Fi from the Device Builder (no USB) |
| Read logs | Device Builder "Logs" view, over Wi-Fi |

A compile on your development machine is not needed. The Device Builder add-on compiles on the Home Assistant server.

## Round trip

1. I update `firmware/esp_touch_panel.yaml` and tell you what to test.
2. In the Device Builder, install the firmware (the stub in `firmware/example/`, with your secrets added in the Device Builder, never in this repo). Only the first install needs USB.
3. Run the checklist for that milestone (below) while the Device Builder **Logs** view is open. Logs run at DEBUG level and include a 60-second diagnostics report.
4. Copy the log into a text file. Check it first and remove anything you consider sensitive. A log can contain your Wi-Fi name and the device's IP address. It should not contain passwords or the API key, but check.
5. Paste the relevant lines to the assistant, or keep the file for yourself, with one or two sentences on what you saw on screen and a description of the screen if it looked wrong.

## Milestone 2 checklist (bring-up)

Capture the log from power-on until you've done all of the following:

- [x] Let it boot for about a minute without touching it.
- [x] Tap each tile once, in order 1, 2, 3, 4.
- [x] Tap the four screen corners once each (top-left, top-right, bottom-left, bottom-right).
- [x] Note on paper: does the screen show the status line and four tiles? Is anything cut off, offset, or showing a coloured edge line? Are the tiles where the log says you touched?

## What the log will answer

| Log line | Answers |
|---|---|
| I2C scan results | Which devices respond and at which addresses, including the touch chip's real address |
| `touch x=… y=…` | Whether touch is mirrored or swapped (corner taps should read near 0/0, 480/0, 0/480, 480/480) |
| `Tile N tapped` | Whether touches land on the right tiles |
| Debug report | Reset reason, free heap, PSRAM size, so memory headroom is known before adding voice |
| Boot errors | Display or touch init failures |

## Walking skeleton: one toggle Tile

Install the integration (copy `custom_components/esp_touch_panel/` into Home Assistant's `config/custom_components/`, restart, then **Add integration → ESP Touch Panel** with the Panel's ESPHome name and a light). The Panel must already be added in the ESPHome integration, which exposes its actions to Home Assistant. Flash the new firmware, then with the Logs view open:

- [x] Tile 1 shows the light's name and On/Off, coloured amber when on.
- [x] Tap Tile 1: the light toggles and the Tile changes colour. The log shows `Tile 1 tapped` then `set_tile 1 ...`.
- [x] Change the light from Home Assistant: the Tile follows. The log shows a new `set_tile`.
- [x] Reset the Panel: after about 5 seconds the log shows `Home Assistant connected` then, within a few seconds, `set_tile`, with the Tile correct and no manual step.

Bring back the log lines for these steps.

## Layouts configured in Home Assistant

Copy the updated `custom_components/esp_touch_panel/` into Home Assistant and restart. An existing Panel entry keeps working (it shows as the four-Tile Layout with its one entity on Tile 1). Flash the new firmware, then with the Logs view open:

- [x] **Settings → Devices & services → ESP Touch Panel → Configure**: choose "Four Tiles", pick lights or switches for the Tiles, submit. The Panel shows four Tiles with the right names, with no reflash. Tiles left empty show "Not set".
- [x] Repeat for each Layout (two side by side, two stacked, large Tile left/right/top/bottom, one Tile filling the screen). Check each Tile sits where described, nothing overlaps the Status bar, and no stray Tile is left showing from the previous Layout.
- [x] Tap every Tile in a few Layouts: each toggles its own entity.
- [x] Submitting a Layout with no entities is refused with an error.
- [x] Memory: in the log, each Layout change prints `set_layout N tiles ... free_internal=... min_free_ever=...`. Bring back those lines for a reset (first push) and for a switch between two Layouts, plus the 60-second diagnostics report. Record the numbers here.
- [x] Wi-Fi power-save: with the Panel idle for a minute, tap a Tile and watch how long the light takes to change. Note anything that feels slow (the decision is in ADR 0003).

## Status bar inside the Safe area

Copy the updated `custom_components/esp_touch_panel/` into Home Assistant and restart. Under **Configure**, pick a weather entity (the new optional field on the first page), submit, then flash the new firmware and, with the Logs view open:

- [x] Status bar shows the Room (`Home`), the time (24 h, correct time zone), the weather condition with temperature, and Wi-Fi strength. The log shows `set_status room='Home' weather='...'`.
- [x] Nothing in the Status bar is clipped at either top corner. If it is, raise `safe_inset` (and `icon_x`) in the YAML and reflash; note the final values in `docs/hardware.md`.
- [x] The weather shows as an icon to the right of the temperature (no words), clear of the clock and Wi-Fi. Change the weather entity's state in Developer tools (for example `sunny`, `rainy`, `snowy`, `fog`, `clear-night`): the icon follows. The first build downloads the icon font, so it needs internet access. Adjust `icon_x` / `temp_x` / `temp_w` if it is cramped.
- [x] Look at the bottom Tiles in the four-Tile Layout: no Tile corner is clipped by the rounded display corners. If one is, increase `grid_x` / reduce the Cell size and record the fix.
- [x] Tap the very bottom edge at the left, centre and right (as low as you can, on the screen edge, not just the Tiles). Bring back the `touch x=... y=...` lines and note which taps registered; the highest y seen is the answer.

## Offline state and reconnect

Flash the new firmware (the integration is unchanged). With the Logs view open:

- [x] Stop Home Assistant (or the ESPHome integration's connection, for example by unplugging the network). Within a few seconds the log shows `Home Assistant disconnected` then `offline=1`; the Tiles keep their last state but are greyed, a warning icon appears left of the clock, and tapping a Tile does nothing (no `Tile N tapped` line).
- [x] Leave it offline for over 15 minutes: the Panel does not reboot (`api.reboot_timeout` is off) and still shows the last state.
- [x] Start Home Assistant again: without touching the Panel, the log shows `Home Assistant connected`, then `set_layout`, `set_status` and `set_tile` lines, then `offline=0`. Tiles are un-greyed and show current state, and taps work.
- [x] Change a light while the Panel is offline, then bring Home Assistant back: the Tile shows the new state.
- [x] Reset the Panel with Home Assistant running: it boots greyed with the icon, then recovers to the right Layout and state with no manual step.
- [x] Reset the Panel while Home Assistant is down, then start Home Assistant: same recovery.

Bring back the log lines for these steps.

## Battery indicator

First copy `firmware/components/axp2101_battery/` (all four files) to `/config/esphome/components/axp2101_battery/` on the Home Assistant server; the Device Builder refuses to save the YAML without it ("Could not find directory '/config/esphome/components'"). Then flash the new firmware (the integration is unchanged). The Panel must be added in the ESPHome integration, which exposes its sensors. With the Logs view open and a battery fitted:

- [x] Status bar shows a horizontal battery and number (no % sign) in the right-hand corner (the Wi-Fi icon sits between the weather and the battery), inside the Safe area and clear of the weather. The battery's fill shrinks with the number, is green, and turns red (with the number) below 15%. Wi-Fi shows as an icon: full at 66% and above, two thirds from 33%, just the base below that.
- [x] On battery (USB unplugged): no yellow bolt on the icon; `usb=0 charging=0`. Plug USB in: the yellow vertical bolt appears on the battery within about 10 seconds and the log shows `usb=1` (and `charging=1` until full).
- [x] Measure the battery voltage with a multimeter at the battery connector (or any known reading) and compare with the logged `vbat`. Bring back both numbers.
- [x] Compare the shown percentage with the voltage: if the log says `(voltage curve)`, the chip's percentage disagreed. Bring back a few `chip_pct` / `vbat` pairs from fully charged, mid, and low.
- [x] Red below 15%: discharge to under 15%, or temporarily test by editing the threshold in the `update_battery` script. The text turns red.
- [x] Rail setup: were the readings sane with no rail setup? Record the answer in `docs/hardware.md`.
- [x] In Home Assistant, the Panel's device page shows Battery, Battery voltage, Battery charging and USB power, and the Battery value matches the screen.

## Several Dashboards and the Dashboard bar

Copy the updated `custom_components/esp_touch_panel/` into Home Assistant and restart, then flash the new firmware. An existing Panel keeps its Layout as the Home dashboard. With the Logs view open:

- [x] Settings > Devices & services > ESP Touch Panel > Configure now opens a menu. Add two Dashboards (name, Layout, entities), so there are at least three. Each Configure session makes one change.
- [x] Rename a Dashboard (Edit or rename), change the order of the two added ones, and remove one. Home is not offered when removing or moving, and nothing can be put before it. With 8 Dashboards, "Add a Dashboard" disappears from the menu.
- [x] The Panel shows one dot per Dashboard along the bottom (the first, Home, is a small house icon) (clear of the rounded corners), the current one bright. The log shows `set_dashboards N dashboards, showing 0`.
- [x] Swipe left: the next Dashboard appears with its own Layout and Tiles, and the bright dot moves right. Swipe right goes back. Swiping right on Home or left on the last does nothing. Log lines: `swipe left`, then `set_layout`, `set_tile`, `set_dashboards`.
- [x] Swipe starting on a Tile, and swipe starting in the gap between Tiles: both switch Dashboard, neither toggles a light (`release moved N px: a swipe, not a tap` in the log).
- [x] Tap a Tile (no movement): it toggles and the Dashboard does not change.
- [x] Switching Dashboard feels quick enough (note the delay). Every switch resends the Layout and every Tile.
- [x] Change a light on another Dashboard: the Panel does not flicker; the new state shows when you reach that Dashboard.
- [x] Bring back the log lines for a few swipes and taps.

## Sensor and scene/script Tiles

Copy the updated `custom_components/esp_touch_panel/` into Home Assistant and restart (the log shows `ESP Touch Panel integration 0.7.0`). The firmware is unchanged: no reflash. Under **Configure**, set a Dashboard (for example "Four Tiles") with a sensor, a scene, a script and a light. With the Logs view open:

- [x] The sensor Tile shows its name with the value and unit (for example `21.5 °C`). Nothing is clipped, including long values and the `°` glyph in a one-Cell Tile.
- [x] Change the sensor (Developer tools > States, or a template sensor): the Tile updates with no tap. The log shows a new `set_tile`.
- [x] Tap the sensor Tile: nothing happens in Home Assistant.
- [x] The scene Tile shows its name with "Scene"; one tap activates the scene (see the Logbook or the lights it controls).
- [x] The script Tile shows "Script"; one tap runs it (its last-triggered time updates).
- [x] Disable or remove a sensor, scene or script entity (or point a Tile at a missing one): the Tile shows "Unavailable".
- [x] A light Tile on the same Dashboard still toggles.

## Detail view and the climate Tile

Copy the updated `custom_components/esp_touch_panel/` into Home Assistant and restart (the log shows `ESP Touch Panel integration 0.8.0`), then flash the new firmware (0.7.0; the boot log shows `ESP Touch Panel firmware 0.7.0`). Under **Configure**, put a climate entity on a Dashboard next to a light. With the Logs view open:

- [x] The climate Tile shows its name with the mode and setpoint (for example `Heat 20°`), amber when not off.
- [x] Tap it: a Detail view fills the Dashboard area with the name, `Now N°`, the setpoint large between `-` and `+`, and a button per mode with the current one amber. Nothing is clipped at the rounded corners (the back button top-left, the second row of mode buttons at the bottom); if it is, inset the view or the controls and record the fix. The log shows `set_detail kind='climate'`.
- [x] `+` and `-` change the setpoint by one step; check the entity in Home Assistant, and that the screen follows. It stops at the entity's min and max.
- [x] A mode button changes the mode in Home Assistant and the amber button moves.
- [x] Change the setpoint or mode from Home Assistant itself: the open Detail view updates.
- [x] Swiping or touching where Tiles are does nothing while it is open. `< Back` returns to the Dashboard with the Tiles current.
- [x] Open it, stop Home Assistant: the view greys and does not respond; start it again: the Detail view is still open and current.
- [x] Reset the Panel with a Detail view open: it comes back showing the same Detail view (the integration keeps it open), and `< Back` still works.
- [x] A light Tile on the same Dashboard still toggles.

## Arc control and climate dial

Copy the updated `custom_components/esp_touch_panel/` into Home Assistant and restart (the log shows `ESP Touch Panel integration 0.9.0`), then flash firmware 0.8.6. Open a climate Detail view with the Logs view open:

- [x] An open ring (gap at the bottom) with a handle; the setpoint large in the centre with its unit, the action line (`Idle`, `Heating`) above it, `Now N°` below it, `-` and `+` in the gap, mode buttons underneath.
- [x] The ring is green while the entity is heating and grey otherwise; a small white dot just inside the ring marks the current temperature.
- [x] Drag the handle: the centre text follows the finger and snaps to the entity's step; it stays within min and max. The log shows one `detail set <value>` on release, and the entity changes once.
- [x] `-` and `+` still step the setpoint; two quick presses build on each other.
- [x] Change the setpoint in Home Assistant: the handle and text move. Do it while holding the handle: the handle and text stay under your finger.
- [x] Nothing is clipped at the rounded corners (ring, `Back`, the second row of mode buttons). If it is, inset it and record the fix.

## Media player view with album art

Preview of the layout: `docs/mockups/media-player-detail.html` (a mock, not a screenshot). Check first that Settings, System, Network has an **internal URL** in Home Assistant that the Panel can reach (an `http://` one is best). Install **integration 0.11.0** (copy `custom_components/esp_touch_panel/` into Home Assistant and restart; the log shows `ESP Touch Panel integration 0.11.0`) and **firmware 0.13.6** (the boot log shows `ESP Touch Panel firmware 0.13.6`; also recopy `firmware/components/` as usual). Both parts must be updated together (`set_detail` gained fields). The art path (`http_request`, `online_image`) and the new view have never run on the device, and the Panel also plays music (about 58 KB internal heap free), so watch memory. First check the build: if it fails, bring back the error. Put a media player that has artwork and a known length (Spotify, Sonos, Cast, Music Assistant...) on a Dashboard. With the Logs view open:

- [x] The media player Tile shows its name and `Playing` / `Paused` / `Off`, amber when not off.
- [x] Play something and tap the Tile: the view shows the album art in the middle on a plain dark background, the track name large and the artist under it at the top, a track bar with elapsed time under its left end and the length under its right end, skip-back / big play-pause / skip-forward (all three white with dark symbols), and `-` bar `82%` `+` for volume. Nothing is clipped at the rounded corners, and a long title or artist stays on one line and ends in dots instead of wrapping.
- [x] The text stays readable and nothing is clipped; note how long the art takes to appear and how it looks while loading.
- [x] The play button shows a pause symbol while playing and a triangle while paused; each button does what it says, and Prev or Next are hidden when the player cannot skip.
- [x] The bar moves along by itself every second while playing, stops when paused, and agrees with the player after a few minutes (no drift).
- [x] Drag the bar and let go: the track jumps there, the times follow your finger while dragging, and the bar does not jump back while your finger is on it. A player that cannot seek ignores the drag.
- [x] `-` / `+` change the volume by 5% and the bar and number follow; change the volume elsewhere and the open view follows.
- [x] Skip to the next track (on the Panel or elsewhere): new art, title, artist and length replace the old ones without a blank flash.
- [x] A player with no artwork (radio, TTS) shows a music note, no error. A track with no length shows no bar or times.
- [x] Only if you have a player that can be switched off (a TV, a Chromecast or a speaker in standby; skip it if not): while it is off its Tile says `Off`; opening it shows its name, `Off` under it and one white power button that turns it on. Music Assistant's players usually go `idle` instead, which is also fine.
- [x] Back to the Dashboard and open it again: art shows again quickly; the log shows no repeated downloads of the same URL.
- [x] Optional, skip if you do not come across it: if some track's art ever fails to show, note the log line `Album art download failed` (very large or progressive JPEGs are the likely cause; the fallback is in ADR 0005). Otherwise nothing to do here.
- [x] While the Panel plays music from Music Assistant (the Sendspin player), open another player's view: art loads, music does not stutter. Note the free heap in the log (music alone leaves about 58 KB).
- [x] The climate Detail view (arc) and the Screenshot still work, and the Screenshot of the media view matches the screen. (On 0.13.0 to 0.13.3 a Screenshot while music played crashed the Panel for lack of memory; from 0.13.6 it should log `Not enough free memory for the JPEG` and serve the last one instead.)

## Screenshot

First copy `firmware/components/panel_screenshot/` (all four files) to `/config/esphome/components/panel_screenshot/` on the Home Assistant server, next to `axp2101_battery`; the Device Builder refuses to save the YAML without it ("Could not find `__init__.py` for component panel_screenshot"). Copy the folder again on every firmware update that touches `firmware/components/` (the YAML carries the version number, the folder carries the code, so a stale folder runs old code under a new version number; the log line `Screenshot taken in N ms (B bytes)` with a byte count means 0.9.1 or later). Then flash firmware 0.9.3 (the integration is unchanged). This is its first compile, so first check the build: if it fails, bring back the error. Then, with the Logs view open:

- [x] The device has a camera entity named `Screenshot`, state `Idle`.
- [x] Opening it shows the screen as it is now, within a few seconds. The log shows `Screenshot taken in N ms`; note N. Also note the times of the three log lines `Screenshot requested ... at T ms`, `Screenshot taken in N ms` and `Screenshot sent (B bytes) at T ms`, and roughly when you clicked: the gaps show whether the delay is before the Panel, in the Panel, or after it.
- [x] Colours are right (not red/blue swapped) and nothing is garbled. If swapped, the B, G, R assumption is wrong.
- [x] Side-by-side with the physical screen it matches for: the Dashboard with Status bar and Dashboard bar, the Quick settings strip, a Detail view and the timer alert. Note any difference (layer compositing is added only then).
- [x] Opening the entity's view (not the download button) shows the current screen by itself, and it refreshes about every 2 seconds while open; closing the view stops it.
- [x] Opening it again gives a fresh picture (change something on the Panel between opens).
- [x] The Panel is unaffected while the picture is taken (touch still works afterwards). Note any visible stall.
- [x] If it fails (no entity, no picture, build error), bring back the log: the fallback is the webhook route in ADR 0004.
- [x] Panel asleep: not testable at first (no sleep state yet; see Screen power and Quick settings). Use the entity's download button for all of the above, not the open view.
- [x] Panel asleep, tested with firmware 0.17.2: see the last box of the Screen power and Quick settings checklist; tick this one when that passes.

## Audio bring-up and chime

Copy `firmware/components/` as usual, then flash firmware 0.11.2 (the boot log shows `ESP Touch Panel firmware 0.11.2`; the integration is unchanged at 0.10.0). This is the first compile with `i2s_audio`, `es8311`, `es7210` and a speaker: first check the build, and if it fails bring back the error. With the Logs view open:

- [x] The device has a button entity `Play chime`. At rest, with the speaker idle, there is no hiss and no pop.
- [x] Pressing it plays a short two-note chime (low then high) from the speaker, clean, with no click at the start or end of it, and the amplifier is quiet again afterwards. Press it five times in a row: same result each time, no reboot.
- [x] The log shows `chime: free_internal=N min_free_ever=M before` and `... after`. Note N and M, and the free heap in the `debug` line; record all in `docs/hardware.md` (about 147 KB was free before audio).
- [x] Display, touch, swiping, Wi-Fi and the Screenshot still work with audio configured, including while the chime plays; no visible stall.
- [x] Note anything odd at boot (a strapping pin warning is expected at build, but the Panel must still boot and not fall into download mode).

## The Panel as a Sendspin media player

Copy `firmware/components/` as usual, then flash firmware 0.12.4 (the boot log shows `ESP Touch Panel firmware 0.12.4`; the integration is unchanged at 0.10.0). You need Music Assistant 2.11.0b4 or newer (record the exact version). This is the first compile with `sendspin`, `media_source`, `speaker_source` and a `mixer`: check the build first, and if it fails bring back the error. Sendspin is experimental in ESPHome 2026.11.1: if anything misbehaves, say so. With the Logs view open:

- [x] Home Assistant has a media player entity `Panel speaker` on the device, showing state and a volume slider.
- [x] Music Assistant lists the Panel as a player (Sendspin). Start a track on it: music plays from the Panel's speaker (16 kHz mono, so thin sound is expected). The log shows `music: free_internal=N min_free_ever=M playing`.
- [x] Pause, resume, next track and volume from Music Assistant, then from Home Assistant's entity, take effect on the Panel. The amplifier is quiet (no hiss) after stopping.
- [x] While music plays, touch, swiping and the Dashboard stay smooth; no reboot over several minutes. Note free internal heap from the `debug` line and `min_free_ever`, and record them in `docs/hardware.md`.
- [x] Press `Play chime` during music: the music dips while the chime plays and returns to the level it had (press it five times: no drift), and the chime is clearly audible over it; the chime is clearly audible, the music is not cut, and the amplifier stays on afterwards. Say if the dip is too little or too much (`decibel_reduction` in `duck_music`). Press it with no music: it still works as in the audio bring-up checklist.
- [x] Set the volume to 100% in Home Assistant: the loudest it gets is clean, with no break-up (the player's `volume_max` is 0.8; if it is still too loud or can go higher, tell me). At 0% the music is just audible (`volume_min` is 0.3, the quietest level you can hear), and the slider feels even from there to 100%.
- [x] Record anything odd (drop-outs, Wi-Fi power-save problems, the Panel not appearing in Music Assistant).

## Detail view for the Panel's own player

Install **integration 0.12.0** (copy `custom_components/esp_touch_panel/` into Home Assistant and restart; the log shows `ESP Touch Panel integration 0.12.0`) and **firmware 0.14.0** (boot log `ESP Touch Panel firmware 0.14.0`; recopy `firmware/components/` as usual). Both together: `set_detail` gained `own`. The firmware now has Sendspin's artwork image (about 113 KB reserved for two 168 x 168 pictures) and text sensors, and heap was already tight (about 58 KB free while music plays), so watch the build and the log. First check the build: if it fails, bring back the error (the Sendspin `image` / `text_sensor` options were checked with `esphome config` only, not compiled). Put the `Panel speaker` media player on a Dashboard as a Tile. Home Assistant must know the Panel's device by the name `esp-touch-panel` (the integration tells the player apart by that device).

- [x] The Panel boots and reconnects as before; note free internal heap while idle and while music plays (`music: free_internal=...`) and record it in `docs/hardware.md`. If music now stutters or the Panel reboots, say so: the picture size (`resize: 168x168`) is the first thing to shrink.
- [x] Stream a track from Music Assistant to the Panel and tap the `Panel speaker` Tile: the view shows the track's title and artist at the top and its album art in the middle, in the same layout as the media player view's.
- [x] Skip to the next track (on the Panel or in Music Assistant): title, artist and art all change.
- [x] A track with no artwork (or stopping the stream) shows the music note, not an error or the previous track's picture.
- [x] Open the view before starting the music, then start it: the text and picture appear without closing the view.
- [x] Play, pause, skip and the volume `-` / `+` act on the Panel's player (check by ear and in Music Assistant).
- [x] Another media player's view (Sonos, Cast...) still shows its art and text as in the media player view checklist, also right after viewing the Panel's own (no leftover picture).
- [x] Back to the Dashboard and the Screenshot still work with the view open.
- [x] Record anything odd (art arriving late or never, text out of step with the music, Sendspin errors in the log).

## Weather Tile and forecast Detail view

Install **integration 0.14.0** (copy `custom_components/esp_touch_panel/` into Home Assistant and restart; the log shows `ESP Touch Panel integration 0.14.0`) and **firmware 0.16.0** (boot log `ESP Touch Panel firmware 0.16.0`). Both together: `set_detail` gained `forecast` and `condition`. The first five boxes were ticked on 0.13.0 / 0.15.0 and need only a quick re-look; the background box is new. The firmware change was checked with `esphome config` only, not compiled: if the build fails, bring back the error. Under **Configure**, set a Tile to a `weather` entity (ideally the same one as the Status bar's weather).

- [x] The weather Tile shows the entity's name, then the condition in words and the temperature (for example `Partly cloudy 12°`).
- [x] Tapping it opens the forecast view: the condition and current temperature on top, then up to five lines like `Mon  Rainy  14° / 8°`, readable and not cut off at the edges or the bottom. `Back` returns to the Dashboard.
- [x] The Status bar weather and the Tile both follow the same entity: change its state in Developer tools (for example `snowy`) and both update, also while the forecast view is open.
- [x] A weather integration that gives no daily forecast shows the conditions with no forecast lines, not an error.
- [x] The view's background follows the condition: change the entity's state in Developer tools through `sunny`, `partlycloudy`, `cloudy`, `rainy`, `pouring`, `snowy`, `lightning`, `lightning-rainy`, `fog`, `clear-night`, `windy`, `hail`. Each shows a sky gradient with its shapes (sun, clouds, rain, snow, moon and stars...) in the top right corner, the corners stay rounded, and the text stays readable. The sunny sky is a slightly light blue.
- [x] Climate and media player views still look as before (plain dark background, no leftover shapes or forecast text) after visiting the weather view. Recheck this one with the backgrounds.
- [x] Record anything odd (line spacing, long condition names, days in the wrong time zone).

## Screen power and Quick settings

Install **firmware 0.17.2** (boot log `ESP Touch Panel firmware 0.17.2`; 0.17.0 and 0.17.1 did not keep the brightness across a reboot); the integration is unchanged (0.14.0). Copy `firmware/components/panel_power/` (all three files) to `/config/esphome/components/panel_power/` next to the other components, as for the Screenshot. The firmware was checked with `esphome config` and a code generation only, not compiled: if the build fails, bring back the error. Open the Logs view; each state change logs `power: state=N brightness=B` (0 awake, 1 dim, 2 asleep). Home Assistant gets a new switch `Wake on pickup` (on by default).

- [x] Leave the Panel alone: after 30 seconds the screen dims to about a quarter of its brightness, after 2 minutes it goes dark. Note the times from the log.
- [x] A touch on the dimmed screen brightens it again at once. A touch on the dark screen wakes it and does **not** press the Tile under your finger (try it on a toggle Tile). The user key (the side button, GPIO18) wakes it too; note which key it was.
- [x] A swipe down starting at the very top (in the Status bar) opens Quick settings: a strip with a brightness slider and a Sleep button. Tapping outside the strip closes it.
- [x] The slider changes the brightness live, down to a clearly dim but visible screen (never off). The setting is kept after a reboot (the log shows `power: brightness setting N% (saved N%)` 15 s after boot, since a Wi-Fi log misses the first lines; wait a couple of seconds after the last slider move before rebooting).
- [x] The Sleep button turns the screen off at once; a touch wakes it.
- [x] The top-edge swipe does not get in the way: Tiles in the top row still toggle on a tap, a swipe left or right from the Status bar still changes the Dashboard, and a tap on the Status bar does nothing.
- [x] Quick settings close by themselves when the Panel dims.
- [x] Pickup: let the Panel sleep (or dim) on a table, then pick it up. It wakes (log `Picked up: waking`). If it never does, or wakes without being touched, note what happened: that decides whether the motion sensor stays. Turning `Wake on pickup` off in Home Assistant stops it.
- [x] Battery: on battery, compare the `Battery` readings over about 10 minutes awake with 10 minutes asleep (the AXP2101 gives no current figure; use the percentage or voltage falling): it should fall clearly slower while asleep.
- [x] Screenshot while asleep: with the Panel dark, the download button on the `Screenshot` entity gives a picture of the awake view (no Quick settings, no dimming), and the Panel is still dark afterwards.

## Voice on demand and the Listening screen

Install **firmware 0.18.3** (boot log `ESP Touch Panel firmware 0.18.3`; 0.18.3 draws the Status bar mic plain unless muted; 0.18.1 started the voice speaker early, 0.18.2 shows the error 5 s after a tap when Home Assistant never starts the pipeline; 0.18.0 lost the first part of spoken replies: the log showed `Cannot receive audio, buffer is full`); the integration is unchanged (0.14.0). Copy `firmware/components/panel_voice/` (all three files) to `/config/esphome/components/panel_voice/` next to the other components, as for panel_power. The firmware was checked with `esphome config` and the unit tests only, not compiled: if the build fails, bring back the error. In Home Assistant, Settings, Devices, the Panel: the device must be adopted as a voice assistant, with an **Assist pipeline** chosen (Whisper, Piper, built-in intents). A new switch `Mic mute` appears. Open the Logs view: each stage logs `voice: stage=N muted=M free_internal=B` (0 idle, 1 listening, 2 thinking, 3 speaking, 4 error). Voice on a Panel with no speaker volume set may be quiet: use the `Panel speaker` volume.

- [x] Tap the Status bar (or a gap between Tiles): the whole screen becomes a blue microphone. Say "turn on the <light>" (a light you have): it happens, the icon goes yellow dots (thinking), green speaker (speaking) with the spoken answer through the speaker, and the Dashboard returns about 2 seconds after the answer ends. Note the log times.
- [x] Tapping a **Tile** still toggles it and does not start voice; a swipe left or right still changes Dashboard; the swipe down from the top still opens Quick settings.
- [x] The key (GPIO18) on an awake Panel starts voice too (one request, not two: the release must not cancel or restart it). On a sleeping Panel the key only wakes it.
- [x] Tap the Listening screen while listening, then while thinking, then while it speaks: each time voice stops at once, the speech stops, and the Dashboard returns.
- [x] Error: turn Home Assistant off (or its Wi-Fi) and tap: a red alert icon appears at once and goes back to the Dashboard after about 3 seconds. (If the Panel stays connected, for example the device is only disabled in Home Assistant, the alert comes after about 5 seconds instead.) Also try with Home Assistant on but Whisper stopped: an error icon should come (within 30 seconds at most). Say what you saw.
- [x] Music playing: the music dips while voice listens and speaks and comes back to its level afterwards; the amplifier is silent (no hiss) afterwards.
- [x] Mic mute: swipe down for Quick settings, tap `Mic on` (it becomes `Mic muted`): the Status bar mic shows red mic-off; tapping the Status bar now does nothing (no Listening screen) and the key does not start voice. Turn it back: voice works. The `Mic mute` switch in Home Assistant follows and is kept across a reboot. Muting during a request ends it.
- [x] The Status bar mic icon sits left of the time, clear of the Room name and the corner (tune `x: -92` if it collides with a long Room name). It is a plain white mic while the mic is on and a red mic-off only when muted (firmware 0.19.0 later made it a grey mic-off on battery).
- [x] The Panel does not dim during a long reply, and still dims 30 s after the screen returns.
- [x] **Microphone channel:** if the first test is not heard (stops at Thinking with nothing recognised), change `mic_channel: left` to `right`, reflash and retry. Say which one works, and record it in `docs/hardware.md`.
- [x] **Memory:** note the lowest `free_internal` in the voice stage log lines over several requests, and `Battery`/Wi-Fi staying normal. Record it in `docs/hardware.md`.
- [x] Touch, the Dashboards, the Screenshot (it does not show the Listening screen) and music still work after several voice requests; no reboot.
- [x] **Screenshot during voice (firmware 0.18.5; copy `firmware/components/panel_screenshot/` again, both files, or the old code stays in the build: 0.18.4 crashed identically for that reason):** 0.18.3 crashed (`std::bad_alloc` in the Screenshot, on battery, after many requests, with the `Screenshot` entity open so Home Assistant asked every 2 s). Install 0.18.4, leave the entity open, and make a dozen voice requests, also while one is speaking. No reboot (no `CRASH DETECTED ON PREVIOUS BOOT`); the picture keeps updating; while the Listening screen is up no picture is taken (the Screenshot waits and updates right after), and the reply is never clipped (no `Cannot receive audio, buffer is full`); if memory is short the log says `Not enough free memory for the JPEG` and the last picture is served again.

## Wake word while charging

Install **firmware 0.19.2** (boot log `ESP Touch Panel firmware 0.19.2`; 0.19.2 ducks music by 30 dB (was 8) while voice runs; 0.19.1 lets the key or a tap start voice while the red error icon is up, which 0.19.0 ignored for 3 s after "no text recognised"); the integration is unchanged (0.14.0). Copy `firmware/components/panel_voice/` again (all three files) to `/config/esphome/components/panel_voice/`. The first build downloads the four stock wake word models (`okay_nabu`, `hey_jarvis`, `hey_mycroft`, `alexa`) from GitHub, so the Device Builder needs internet. The firmware was checked with `esphome config` and the unit tests, not run on the device: if the build fails or the Panel restarts, bring back the log. A new `Wake word` dropdown appears on the Panel's device in Home Assistant (under Configuration). In the Logs view `voice: usb power=N free_internal=B` appears when the cable goes in or out, `voice: wake word: <name>` when the dropdown changes, and `Wake word: <name>` when one is heard.

- [x] **Charging:** with the cable in, the Status bar mic is a white microphone. Say "okay nabu", then "turn on the <light>": the Listening screen comes up at once (blue microphone), the request goes through as in the voice on demand checklist, and the Dashboard returns. Say "okay nabu" again straight afterwards: it works again (the wake word listens again once the screen has gone).
- [x] **On battery:** unplug the cable (the bolt goes). Within a few seconds the Status bar mic becomes a grey mic-off (not red). Saying "okay nabu" does nothing; a tap on the Status bar or a gap, or the key, still starts voice.
- [x] **No reboot:** plug in and unplug three times: each time the icon and the behaviour follow within a few seconds, with no restart (no `CRASH DETECTED ON PREVIOUS BOOT`, uptime keeps going).
- [x] **Mic mute:** with the cable in, mute from Quick settings: the icon is a red mic-off and the wake word does nothing. Unmute: the white mic and the wake word are back.
- [x] **Dropdown:** the `Wake word` select offers okay nabu, hey jarvis, hey mycroft and alexa, and starts on okay nabu. Choose "hey jarvis": it starts voice and "okay nabu" no longer does. Reboot the Panel: the choice is kept. Say which words you tried; wake words that fail often are worth a note (the models' sensitivity is a later tweak).
- [x] **Sleeping Panel:** with the cable in and the screen asleep, the wake word wakes the screen and shows the Listening screen.
- [x] **Key right after an error (0.19.1):** make a request that is not understood (say nothing), and press the key while the red icon is still up: a new Listening screen starts at once, every time.
- [x] **Voice over music (0.19.2):** music at high volume, press the key (or tap) and ask for something a dozen times: the music drops to almost silent while the Listening screen is up and most requests are recognised (0.19.1: about half were "no text recognised"). The wake word over loud music is still unreliable (see `docs/hardware.md`).
- [x] **30 minutes, everything on:** with the cable in, Wi-Fi, the Bluetooth beacon, the screen, music playing for part of it, a few voice requests (by wake word and by tap) and the Screenshot entity open, leave the Panel for at least 30 minutes: no restart. Bring back the log lines `voice: stage=...` and `usb power=...` (they carry `free_internal`) from the start, middle and end, and say whether memory trended down. Also unplug for a minute in the middle and plug back in.
- [x] Touch, the Dashboards, the Screenshot and music still work afterwards.

## Volume slider and icons in Quick settings

Install **firmware 0.20.0** (boot log `ESP Touch Panel firmware 0.20.0`); the integration is unchanged (0.14.0).

- [x] **Layout:** swipe down from the top edge. Quick settings shows, top to bottom, a brightness slider, a volume slider, Mic and Sleep; neither slider has a text label. The strip is fully on screen.
- [x] **Brightness icons:** an empty circle at the left end and a sun (circle with rays) at the right end. The slider still dims and brightens the screen, and the level is kept across a reboot.
- [x] **Volume icons:** a small speaker with one wave at the left end and a larger speaker with several waves at the right end.
- [x] **Live:** play music to the Panel, open Quick settings and drag the volume slider: the music gets quieter and louder while you drag, with no sound of its own from the slider.
- [x] **Same number everywhere:** the slider's level matches the Detail view's volume and the `Panel speaker` volume in Home Assistant. Change it in Home Assistant, or with - and + in the Detail view, then open Quick settings: the slider is at the new level. Change it in Home Assistant while Quick settings is open: the slider follows.
- [x] **Shared level:** the chime and spoken replies get quieter and louder with the slider too, as they share the speaker (expected). Volume kept across a reboot.
- [x] **Closing:** tapping the scrim closes Quick settings; the Panel dimming closes it.

## Timer tile, chime and alert

Install **firmware 0.21.0** (boot log `ESP Touch Panel firmware 0.21.0`) **and integration 0.15.0** (copy `custom_components/esp_touch_panel/` and restart Home Assistant; the log says `ESP Touch Panel integration 0.15.0`). Copy `firmware/components/panel_timers/` (all three files) to `/config/esphome/components/panel_timers/` next to the other components, as for panel_voice. The firmware was checked with `esphome config` and the unit tests only, not compiled: if the build fails, bring back the error. In Home Assistant, Settings, Devices, ESP Touch Panel, Configure, edit a Dashboard (for example Home): the Tile form now ends with `Timer tile`; choose a Tile (say Tile 2) and save. The Panel needs the Assist pipeline from the voice on demand checklist. The log shows `timers: set_timer_tile N` when the Dashboard is pushed, and `timers: alert up: '<name>'` / `timers: alert dismissed`.

- [x] **Placing it:** that Tile shows `Timers` and `No timers`. Choose it for a Tile on another Dashboard too (and on a `One Tile filling the screen` Dashboard): it works on any Dashboard, and swiping between Dashboards shows `No timers` only on the Dashboards that have the Tile (the other Tiles are unchanged). Tapping the Timer tile does nothing.
- [x] **Set a timer by voice:** say "set a timer for 2 minutes" (tap the Status bar first). The reply is spoken, and the Timer tile shows `Timer  1:59`, counting down every second, on the Dashboard you are looking at (also when voice was started from another Dashboard: swipe over to it). Try a name: "set a pasta timer for 5 minutes" shows `Pasta  4:5x`.
- [x] **Several timers:** set two or three more (different lengths). They show soonest first, one per line. With more than three the last line says `+N more`.
- [x] **Cancel:** "cancel the pasta timer" removes its line at once (within a second). Cancelling the last one goes back to `No timers`.
- [x] **Finish:** set a 10 second timer. When it ends the Panel plays the chime and the whole screen turns dark red with an alarm icon and the timer's name. The chime repeats about every 4 seconds. Touching anywhere ends it (chime stops, the Dashboard is back), and the Timer tile no longer lists that timer.
- [x] **On any Dashboard, over anything:** with the alert due, be on a Dashboard without a Timer tile, then in a Detail view, then with Quick settings open, then asleep (screen dark; the alert wakes the screen) and then on the Listening screen: each time the alert shows over it. After touching, the screen you were on is still there.
- [x] **Two finish together:** set two 10 second timers (or one while the alert is up): the alert shows one name and `+1 more`; one touch ends both.
- [x] **Kept awake:** leave the alert up for a minute: the screen does not dim. The chime stops after about two minutes, the screen may then dim, but the alert stays until touched (a touch wakes it first, then a second touch dismisses it).
- [x] **Music:** with music playing, the chime plays over it, ducked like the voice replies, and the music comes back after the touch.
- [x] Touch, the Dashboards, the Screenshot and voice still work afterwards; no reboot.
- [x] Record anything odd (long timer names on the alert, how the Tile looks with three timers, the chime volume).

## List tile and to-do list view

Install **firmware 0.22.0** (boot log `ESP Touch Panel firmware 0.22.0`) **and integration 0.16.0** (copy `custom_components/esp_touch_panel/` and restart Home Assistant; the log says `ESP Touch Panel integration 0.16.0`). Both together: `set_detail` gained `items` and the Panel sends a new `tick` action. The firmware was checked with `esphome config` only, not compiled: if the build fails, bring back the error. You need a to-do list in Home Assistant with a few open items (Settings, Devices & services, Add integration, Shopping list gives `todo.shopping_list`). In Settings, Devices, ESP Touch Panel, Configure, edit a Dashboard and choose that `todo` entity for a Tile. Adding items by voice is the separate Voice list work (see the Voice list checklists below), not checked here.

- [x] **The Tile:** it shows the list's name and up to three open items, one per line, then `+N more`. A list with nothing open shows `All done`.
- [x] **Opening:** tapping the Tile opens the list view: `Back` top left, the list name, `N to do` top right, one row per open item (a box and the text, long text cut with dots), and `+N more` under the rows when more than six are open.
- [x] **Ticking:** touch a row. Within a second it disappears, the count drops, and the item is marked done in Home Assistant (Settings, Areas, or the To-do page: it is under completed). Tick the others; with none left the view says `All done` large in the middle.
- [x] **Changes elsewhere:** with the list view open, add an item in the Home Assistant app or web. It appears on the Panel within a couple of seconds. The same with the Dashboard showing (the Tile follows). Renaming an item without adding or ticking one may not show until the next change (the entity's state does not change): note whether that matters.
- [x] **Back:** `Back` returns to the Dashboard with the Tile updated. Other Tiles, swiping, the Timer alert and voice still work.
- [x] **Offline:** stop Home Assistant or the Panel's connection while the list is open: the view dims and ticks do nothing; they work again after reconnect.
- [x] Record anything odd (row text size, how the Tile looks with three items on a small Tile, a long list).

## Room detection and Dashboard switching

Install **firmware 0.23.6** (boot log `ESP Touch Panel firmware 0.23.6`; 0.23.6 moves the LVGL draw buffer to PSRAM and turns the iBeacon back on; 0.23.0 to 0.23.3 ran out of internal RAM with Bluetooth, and 0.23.4 and 0.23.5 had it off. Check first that it boots, stays up past 60 s, voice and the wake word work, and the screen still redraws smoothly (the draw buffer is now in PSRAM); 0.23.0 crashed at boot with the beacon, `pthread: Failed to create task!`, and the OTA rolled back to 0.22.0) **and integration 0.20.0** (copy `custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.20.0`). Both together: `set_dashboards` gained `pinned`, and the Panel sends new `touch` and `pin` events. The firmware compiled but has not run on the Panel. Set up Bluetooth and Bermuda first, following `docs/rooms.md`: two proxies in two areas, Bermuda tracking the iBeacon, and two Dashboards besides Home each linked to one of those areas. With the Logs view open:

- [x] **Memory, before anything else (done 2026-12-11, firmware 0.23.6, 33 minutes, USB power, one voice request, see `docs/hardware.md`):** boot and leave the Panel alone for 30 minutes with the beacon on. It must not restart (the log shows no new boot banner). Note the lowest `free_internal` from the 60-second diagnostics report, and also with voice used once (wake word needs USB power) and with the Wi-Fi quiet. Record both in `docs/hardware.md`.
- [x] **Beacon:** in Bermuda (or the proxies' Bluetooth advertisement monitor) the Panel's iBeacon is seen and its area sensor shows a Room.
- [x] **Configure:** Configure shows **Room source**; pick the Bermuda area sensor. Editing a Dashboard (not Home) shows a **Room** choice; Home has none.
- [x] **Status bar:** it shows the Room's name (and `Home` with the sensor `unknown`, which you can set from Developer tools, States).
- [x] **Walk between the two proxy Rooms** without touching the Panel: the Status bar names the new Room straight away, and the Dashboard changes about 5 seconds later, to the one linked to that Room. Note how long Bermuda takes to notice you moved.
- [x] **Touch holds it:** change Room, then touch the screen (even an empty spot) every few seconds: the Dashboard does not change until 5 seconds after the last touch.
- [x] **Pin:** tap the pin icon (bottom right): it turns amber. Walk to the other Room: the Status bar changes, the Dashboard stays. Tap the pin again: it greys, the Dashboard stays, and the next change of Room switches it.
- [x] **No Room:** with no Room detected (carry it out of range, or set the sensor to `not_home`), the Home dashboard shows after 5 seconds and the Status bar says `Home`.
- [x] **Swipe:** swipe to another Dashboard by hand: it is not switched back while you stay in the Room.
- [x] **Detail view:** open a Detail view, change Room and leave it alone: after 5 seconds it closes and the Room's Dashboard shows.
- [x] Record anything odd (flapping between Rooms, the pin icon's position and size near the corner, voice or music while the beacon runs).

- [x] **Heap report (firmware 0.23.5, for the Bluetooth memory problem):** install 0.23.5 (the beacon is still off) and keep the USB log open from reset. Save the whole log. It holds `heap:` lines: `boot p800 ...` through `boot p-100 (all started)` (the drop between two lines is what started in between), then `t+20s` and `t+60s` with one line per FreeRTOS task, then `every 5 min`. Each line gives `internal: free / min_free / largest / allocated`, `dma free` and `psram free`. The firmware was checked with `esphome config` only, not compiled: if the build fails, bring back the error.

## Voice list: pick it and the integration applies it

Install **integration 0.17.1** (copy `custom_components/esp_touch_panel/` and restart Home Assistant; the log says `ESP Touch Panel integration 0.17.1`). The firmware is unchanged (0.22.0). You need a to-do list in Home Assistant (for example `todo.shopping_list`). Saying "put milk on the list" is covered by the later Voice list checklists, not checked here; releasing the list again is the next one.

- [x] **The menu:** Settings, Devices, ESP Touch Panel, Configure now lists `Voice list (the to-do list "list" means)` after the weather entry. Its picker offers only to-do lists, and saving it empty is fine.
- [x] **Choosing:** pick your to-do list and save. In Settings, Voice assistants, Expose, the list is exposed to Assist; in the entity's settings, Voice assistants, Aliases, it has the alias `list` next to any aliases it had before. It does not have `shopping list`.
- [x] **Your own settings are kept:** an alias you had added stays; if you had exposed the list yourself before, it is still exposed and nothing about it changed.
- [x] **Saving again:** open Configure, Voice list, save the same list again, and restart Home Assistant: the aliases do not gain a second `list`.
- [x] **Other options kept:** after choosing, the Dashboards and the weather entity are as before; changing the weather or a Dashboard keeps the Voice list.
- [x] **A deleted list:** choose a list, then remove that to-do integration and restart: the Panel still loads and the log says `Voice list todo.... is not in the entity registry`.
- [x] Record anything odd.

## Voice list: release it on change, clear and delete

Install **integration 0.18.0** (copy `custom_components/esp_touch_panel/` and restart Home Assistant; the log says `ESP Touch Panel integration 0.18.0`). The firmware is unchanged (0.22.0). You need two to-do lists (for example `todo.shopping_list` and a second one from the Local To-do integration) and the Voice list set to the first.

- [x] **Changing:** Configure, Voice list, pick the second list and save. The first list no longer has the alias `list` and is no longer exposed to Assist; the second has the alias `list` and is exposed. Only one list answers to "list".
- [x] **Your own settings are kept:** an alias you had added to the first list is still there. If you had exposed a list yourself before choosing it, it is still exposed after it is released.
- [x] **Clearing:** Configure, Voice list, empty the picker and save. The alias `list` and the exposure the integration added are gone from the list.
- [x] **Deleting the Panel:** choose a list again, then delete the Panel's entry (Settings, Devices, ESP Touch Panel, three dots, Delete). The list loses the alias `list` and the exposure; its other aliases stay.
- [x] **A vanished list:** choose a list, remove that to-do integration, then clear the Voice list: no error in the log.
- [x] Record anything odd.

## Voice list: refuse a clash, naming the entity

Install **integration 0.19.0** (copy `custom_components/esp_touch_panel/` and restart Home Assistant; the log says `ESP Touch Panel integration 0.19.0`). The firmware is unchanged (0.22.0). You need two to-do lists, and ideally a second Panel entry (or skip that item).

- [x] **Another entity called "list":** add the alias `list` yourself to one to-do list (Settings, Entities, the entity, Voice assistants, Add alias). On a different to-do list, Configure, Voice list, pick it and save. The picker shows an error naming the entity that has `list`; nothing changed on either entity.
- [x] **Previous choice intact:** with a Voice list already chosen, make a refused choice as above. The earlier list still has the alias `list` and the exposure, and the options still show it.
- [x] **Re-choosing:** open Voice list on a Panel that already holds a list, pick the same list and save: no error.
- [x] **Another Panel:** with a second Panel entry on a different list, choosing a different list shows an error naming the first Panel's list; nothing changed. Skipped on the device (needs a second Panel); covered by the automated test.
- [x] Record anything odd.

## Voice list: say "put milk on the list"

Install **integration 0.19.0** (already installed if you did the Voice list clash checklist). The firmware is unchanged (0.22.0). Copy `custom_sentences/en/voice_list.yaml` to `/config/custom_sentences/en/voice_list.yaml` and restart Home Assistant (see `docs/voice-list.md`). You need two to-do lists (for example `todo.shopping_list` and a second one) and a List tile on a Dashboard bound to the first.

- [x] **Saying it:** with the Voice list set to the first list, say "put milk on the list". The Panel answers and `milk` is added to that list. Note whether you needed to reload Assist after choosing the list (the docs expect not).
- [x] **Other phrasings:** "add eggs to the list", "add bread to my list", "we need butter on the list", "please put rice on the list": each adds the item. Note any that fail.
- [x] **The List tile:** the Tile bound to the same list shows the new items within a couple of seconds.
- [x] **"The shopping list":** "add tea to the shopping list" goes to Home Assistant's built-in shopping list, unless you gave another to-do list the alias `shopping list` yourself (then that list answers, which is your own alias at work, not the integration's).
- [x] **Changing the list:** switch the Voice list to the second list; "put jam on the list" lands on the second list, and the first no longer answers to "list".
- [x] **Clearing:** clear the Voice list; the list loses the alias `list` and the exposure the integration added. "Add milk to my list" is then taken by Home Assistant's built-in shopping-list sentence (its "shopping" is optional), so it targets the built-in shopping list, not your former Voice list. Developer tools, Assist shows `HassShoppingListAddItem` for it.
- [x] **A refusal:** add the alias `list` yourself to a list and choose another as the Voice list: the picker shows the error naming the entity.
- [x] Record anything odd, and the answers to the two open questions in `docs/voice-list.md` (phrasings, reload).

## Second Room Bluetooth proxy

Install **proxy firmware 0.1.0** (`firmware/ble_proxy.yaml` on the spare Elegoo ESP32; steps in `docs/rooms.md`). The Panel's firmware (0.23.0) and the integration (0.20.0) are unchanged. You need Bermuda set up for the Panel's beacon and the first Room's proxy (see Room detection and Dashboard switching).

- [x] **Flashing:** `esphome run ble_proxy.yaml` from the personal computer builds and flashes the board over USB; the log says `Bluetooth proxy firmware 0.1.0`.
- [x] **Home Assistant:** the device `Bluetooth Proxy 2` appears under ESPHome with firmware version 0.1.0, and you can give it an area.
- [x] **Area:** with the area set to the second Room, the proxy shows in that area and Bluetooth proxying is active on it (note where Home Assistant shows this).
- [x] **Bermuda:** the Panel's iBeacon (`6f0e5a1c-...`) lists readings from both proxies.
- [x] **Carrying the Panel:** carry the Panel between the two Rooms: the area sensor, the Status bar's Room name and the Dashboard follow (as in the Room detection and Dashboard switching checklist).
- [x] Record anything odd (flapping, dropouts, the proxy rebooting, Wi-Fi trouble).

## Nickname for a Tile; done 2026-12-11, firmware 0.24.2, integration 0.21.1

Install **firmware 0.24.2** (boot log `ESP Touch Panel firmware 0.24.2`; copy `firmware/components/panel_text/` to `/config/esphome/components/panel_text/` next to the other components, as for panel_voice) **and integration 0.21.1** (copy `custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.21.1`). Both together, as the firmware changes how names are drawn and the integration sends the Nicknames. The firmware was checked with the unit tests only, not compiled (`esphome config` could not run here): if the build fails, bring back the error. In Settings, Devices, ESP Touch Panel, Configure, edit a Dashboard, the Tiles step now has a `Nickname N (optional)` box under each Tile. No reflash or restart after saving.

- [x] **Setting one:** give Tile 1 (a light) the Nickname `Ceiling` and save: within a second the Panel's Tile 1 reads `Ceiling` instead of the entity's name. The value (`On` or `Off`) and the colour still follow the light.
- [x] **Fit:** type a long entity name's worth, 20 ordinary characters (`Living room lamp 123`) on a one-Cell Tile (Four Tiles Layout): it fits with no cut-off or wrap; a Nickname too wide for the Tile (`Living room ceiling` with capitals, or 20 W's) wraps onto a second line at a space, staying inside the Tile with the value still below it, and a long word with no space breaks rather than runs off; check this on a one-Cell Tile and a Tile on a Layout with a wide Tile. The box takes no return: the split is always at a space. Try 21 characters: the form refuses it, with `A Nickname can have at most 20 characters.` under that box, and nothing is saved.
- [x] **Blank and spaces:** `  Hall  ` shows `Hall`; clearing the box (or only spaces) brings the entity's own name back.
- [x] **Detail view:** give a climate, a media player and the to-do list (List tile) a Nickname each: the opened view's title is the Nickname (the weather view has no title to check; note it).
- [x] **Only a display name:** the entity is not renamed in Home Assistant, and `Hey Jarvis, turn on the <entity's name>` still works while the Nickname does not.
- [x] **Characters:** the Nickname `Café` shows `Caf?` (the font has no é) and `Tom's` shows as typed; neither is blank.
- [x] **Timer tile:** make Tile 2 the Timer tile with the Nickname `Kitchen`: the Tile's heading is `Kitchen` and the countdowns still show under it; without a Nickname it is `Timers`.
- [x] **Kept:** rename the Dashboard, then change a Tile's entity, then change the Layout to fewer Tiles and back: Nicknames stay for Tiles that remain and are gone for Tiles that were dropped.
- [x] **Not set:** a Tile left empty still says `Not set`, whatever Nickname the box held.
- [x] **Survives:** reboot the Panel, then restart Home Assistant: the Nicknames are back each time with no manual step.
- [x] Touch, swiping, the Timer alert and voice still work; no reboot. Check the free internal heap line in the log has not dropped.
- [x] Record anything odd (a Nickname that does not fit, a character that drew blank instead of `?`).

## Tile colour; done 2026-12-11, firmware 0.25.0, integration 0.22.0

Install **firmware 0.25.0** (boot log `ESP Touch Panel firmware 0.25.0`; copy `firmware/components/panel_text/` to `/config/esphome/components/panel_text/`, as it gains `tile_colours.h`) **and integration 0.22.0** (copy `custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.22.0`). Both together: the integration sends `colour` and `fill` in every Tile push, which an old firmware refuses. The firmware was checked with `esphome config` and the unit tests only, not compiled on a device build: if the build fails, bring back the error. In the Tiles step each Tile now has a `Colour N (optional)` dropdown of 16 names. No reflash or restart after saving.

- [x] **Picker:** the dropdown lists 16 colours by name (Red, Orange, Yellow, Lime, Green, Mint, Teal, Cyan, Sky, Blue, Indigo, Purple, Pink, Magenta, Brown, White) and can be cleared.
- [x] **Switchable fill:** give a light the colour Blue and save: while off the Tile is grey; turn the light on from Home Assistant and the Tile turns blue straight away; off again and it is grey. Same with a switch, a fan, a climate (not off) and a media player (not off).
- [x] **Never-on fill:** colour a sensor, a scene, a script, the weather Tile, the List tile and the Timer tile: each is filled with its colour always, with no entity change needed.
- [x] **No colour:** a Tile with no colour is amber while on and grey otherwise, as before.
- [x] **Unavailable:** with a coloured light on, make it unavailable (unplug it, or disable the entity): the Tile goes grey and says `Unavailable`.
- [x] **Text readability:** give a Tile each of the 16 colours in turn (a never-on Tile such as a sensor shows the fill without switching anything): the label and value are light on Red, Green, Teal, Blue, Indigo, Purple, Magenta and Brown, and dark on Orange, Yellow, Lime, Mint, Cyan, Sky, Pink and White, and readable on every one.
- [x] **Fit:** check a coloured Tile on every Layout (four, side by side, stacked, big left, big right, big top, big bottom, single): the fill covers the whole Tile, the text stays inside it, and the Nickname wrap still works on a colour.
- [x] **Colour alone and Nickname alone:** a colour with no Nickname keeps the entity's name; a Nickname with no colour looks as in the Nickname checklist.
- [x] **Kept:** rename the Dashboard, change a Tile's entity, make it the Timer tile, change the Layout to fewer Tiles and back: colours stay on Tiles that remain, are gone for dropped ones. A Tile left empty stays `Not set` and plain.
- [x] **Survives:** reboot the Panel, then restart Home Assistant: the colours are back each time with no manual step.
- [x] Touch, swiping, the Timer alert and voice still work; no reboot. Check the free internal heap line in the log has not dropped.
- [x] Record anything odd (a colour that looks wrong on the screen, text hard to read).

## Tile icon; done 2026-12-16, firmware 0.26.5, integration 0.23.0

Install **firmware 0.26.5** (boot log `ESP Touch Panel firmware 0.26.5`; copy `firmware/components/panel_text/` to `/config/esphome/components/panel_text/`, as it gains `tile_icons.h`) **and integration 0.23.0** (copy `custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.23.0`). Both together: the integration sends `icon` in every Tile push, which an old firmware refuses. 0.26.5 was compiled with ESPHome (app partition 65% free), not run on a device; if your build fails, bring back the error. In the Tiles step each Tile now has an `Icon N (optional)` dropdown of 39 names. No reflash or restart after saving.

- [x] **Picker:** the dropdown lists 39 icons by name (Light bulb ... Coffee maker) and can be cleared.
- [x] **Defaults:** with no icon chosen, a light shows a light bulb, a switch a toggle, a fan a fan, a climate a thermostat, a media player a speaker, the weather Tile a cloud/sun, a sensor an eye, a scene a palette, a script a script, a to-do list a checklist, the Timer tile a timer. A "Not set" Tile shows no icon.
- [x] **Own icon:** give an entity the icon `mdi:floor-lamp` (entity settings, Icon) and leave the Tile's icon empty: the Tile shows the floor lamp. Give it `mdi:rocket-launch` (not in the set): the kind default shows.
- [x] **Chosen icon:** choose an icon for a Tile and save: it shows at once, and wins over the entity's own icon.
- [x] **Placement:** the icon is 56 px, centred horizontally with its centre a third of the way down every Tile, and the text (18 px, every line centred) has its centre two thirds down, so the gap above the icon and the gap below the text are about even on every Tile height (also check after changing Layout without a reboot). On the single Layout (one big Tile) the icon is 112 px and the text 36 px, still at a third and two thirds, and a 20-character Nickname wraps inside the Tile; switching to and from the single Layout without a reboot gives the right sizes each way (from single to four Layout, Tile 1 must go back to the small icon and text), and big-left, big-right, big-top and big-bottom Tiles keep the smaller sizes. On every Layout (four, side by side, stacked, big left, big right, big top, big bottom, single) nothing overlaps or leaves the Tile, including a two-line Nickname of 20 characters, a List tile with three items and "+N more" on a one-Cell Tile, and a Timer tile with several timers. The text is easier to read than before.
- [x] **Colour:** the icon is readable on every Tile colour (light on dark colours, dark on light) and on the amber on and grey off Tiles.
- [x] **Old Dashboard:** a Dashboard saved before this feature shows default icons and looks otherwise as before.
- [x] **Kept:** rename the Dashboard, change a Tile's entity, make it the Timer tile, change the Layout to fewer Tiles and back: icons stay on Tiles that remain and are gone for dropped ones.
- [x] **Survives:** reboot the Panel, then restart Home Assistant: the icons are back each time with no manual step.
- [x] **Heap:** record the free internal heap line in the log (`heap:` after boot, at 60 s) and compare with the value before this update: no drop that threatens headroom (the font is in flash, so it should be unchanged).
- [x] Touch, swiping, the Timer alert and voice still work; no reboot.
- [x] Record anything odd (an icon that looks wrong, blank or overlapping text).

## Touch Panel Editor: shell and Tile editing; done 2026-12-16, integration 0.24.2, firmware 0.26.5

Install **integration 0.24.2** (0.24.0 and 0.24.1 left "Unsaved changes" stuck after a save; copy `custom_components/esp_touch_panel/`, including the new `frontend/` folder, to `/config/custom_components/esp_touch_panel/`, then restart Home Assistant; the log says `ESP Touch Panel integration 0.24.2`). Firmware stays at **0.26.5**: nothing to flash. Do the browser steps on a desktop browser (hard refresh with Ctrl/Cmd+Shift+R the first time, as Home Assistant caches the page) and again on your phone in the Home Assistant app.

- [x] **Sidebar:** an entry titled `Touch Panel Editor` appears for your admin user and opens the Editor. Log in as a non-admin user (or check their sidebar): no entry, and opening `/touch-panel-editor` shows nothing useful.
- [x] **Loads:** each Dashboard is a tab; opening one shows a card per Tile (Tile 1..N) with the entity, Nickname, Colour and Icon exactly as you had them saved before updating; the Colour dropdown lists 16 names and the Icon dropdown 39, both with `Default` to clear.
- [x] **Entity picker:** the Entity box is Home Assistant's entity picker offering lights, switches, fans, sensors, scenes, scripts, climate, media players, weather and to-do lists only.
- [x] **Edit and Save:** change Tile 1's entity and Nickname and press Save: `Saved` shows and, within a second, the Panel's Tile 1 changes. Before pressing Save, the Panel did not change.
- [x] **Unsaved cue:** after a change, the tab shows a dot, `Unsaved changes` appears next to Save and Save is enabled; they go away after a successful save (and stay gone while the page sits idle for a minute, as Home Assistant updates it). Typing in the Nickname box keeps the cursor (no redraw while typing).
- [x] **Errors:** type a 21-character Nickname and Save: the error appears under the Nickname box, the Panel does not change, and Home Assistant's stored value is unchanged after a reload. The box's hint says `Up to 20 characters`, taken from the integration. Clear every Tile (and the Timer tile) and Save: `Set at least one Tile` appears.
- [x] **Colour and icon:** choose a colour and an icon for a Tile and Save: the Panel shows them; choose `Default` for each and Save: the Tile returns to its default look (and, in Developer tools, the options hold no `colour` or `icon` for it).
- [x] **Timer tile:** choose Tile 3 as the Timer tile and Save: the Panel's Tile 3 is the Timer tile and its entity box is replaced; choose `None` and Save: it is gone.
- [x] **Other Dashboards:** switch tabs with unsaved changes on one: the dot stays on that tab and its edits are kept until you reload the page; saving one Dashboard changes only that Dashboard: after saving Dashboard A, A has no dot or cue while B keeps both.
- [x] **Configure:** Settings, Devices, ESP Touch Panel, Configure: the menu has no Tiles step. Edit or rename a Dashboard, change its Layout, and Submit: it saves at once; Tiles that remain (with their Nickname, colour and icon) are kept, Tiles that no longer exist are gone. Add a Dashboard: it appears with every Tile `Not set`, and you set its Tiles in the Editor.
- [x] **Phone:** the same steps work on a phone: the fields stack in one column, the menu button opens the sidebar, and nothing is cut off.
- [x] **Survives:** restart Home Assistant: the Editor loads with what you saved and the Panel shows it.
- [x] Record anything odd (a field that does not show, an error shown against the wrong box, a page that does not load).

## Touch Panel Editor: colour grid; done 2026-12-16, integration 0.25.1, firmware 0.26.5

Install **integration 0.25.1** (copy `custom_components/esp_touch_panel/` to `/config/custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.25.1`). Firmware stays at **0.26.5**: nothing to flash. Hard refresh the Editor (Ctrl/Cmd+Shift+R) the first time, and repeat the steps on your phone.

- [x] **Swatch:** each Tile's Nickname line ends with a small swatch showing the Tile's colour (hatched if it has none); the Colour dropdown is gone.
- [x] **Grid:** clicking the swatch opens a 4x4 grid of the 16 colours (red, orange, yellow, lime / green, mint, teal, cyan / sky, blue, indigo, purple / pink, magenta, brown, white). Clicking elsewhere or pressing Escape closes it.
- [x] **Names:** hovering a colour shows its exact name; hovering the swatch shows the chosen colour's name (no name is written beside it).
- [x] **Keyboard:** Tab to the swatch, Enter opens the grid with focus on the selected colour (or the first), arrow keys move, Enter or Space chooses, Escape closes and returns to the swatch. A screen reader reads each colour's name.
- [x] **Choose and Save:** choose a colour and the `Unsaved changes` cue appears; Save: the Panel shows the Tile in that colour. Change to another colour and Save: it changes.
- [x] **Clear:** open the grid, press `Clear` and Save: the Tile returns to its default look, and the stored options hold no `colour` for it.
- [x] **Phone:** the grid opens, fits the screen and can be tapped; the Nickname box stays usable beside the swatch.
- [x] Record anything odd (a grid cut off at the screen edge, a colour not matching the Panel).

## Touch Panel Editor: icon grid; done 2026-12-18, integration 0.26.1, firmware 0.26.5

Install **integration 0.26.1** (0.26.0 had no arrow-key route to Clear) (copy `custom_components/esp_touch_panel/` to `/config/custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.26.1`). Firmware stays at **0.26.5**: nothing to flash. Hard refresh the Editor (Ctrl/Cmd+Shift+R) the first time, and repeat the steps on your phone.

- [x] **Swatch:** each Tile's Nickname line ends with the colour swatch and an icon swatch showing the Tile's icon (hatched if it has none); the Icon dropdown is gone.
- [x] **Grid:** clicking the icon swatch opens a grid of the 39 icons, each drawn as an icon (not blank or a name). Clicking elsewhere or pressing Escape closes it.
- [x] **Names:** hovering an icon shows its exact name (for example `floor-lamp`); the selected icon's name is the swatch's hover text.
- [x] **Keyboard:** Tab to the icon swatch, Enter opens the grid with focus on the selected icon (or the first), arrow keys move (Down or Right past the last icon lands on `Clear`, Up or Left leaves it; Tab reaches it too), Enter or Space chooses, Escape closes and returns to the swatch. A screen reader reads each icon's name. The same holds for the colour grid.
- [x] **Choose and Save:** choose an icon and `Unsaved changes` appears; Save: the Panel shows that icon on the Tile. Change to another and Save: it changes.
- [x] **Clear:** open the grid, press `Clear` and Save: the Tile shows its default icon (the entity's own if in the set, else the kind default), and the stored options hold no `icon` for it.
- [x] **Phone:** the grid opens, fits the screen and can be tapped; the Nickname box stays usable beside the two swatches.
- [x] Record anything odd (a grid cut off at the screen edge, an icon that draws in the Editor but not on the Panel, or the reverse).

## Touch Panel Editor: Dashboard management; done 2026-12-18, integration 0.28.4, firmware 0.26.5

Install **integration 0.27.0** (copy `custom_components/esp_touch_panel/` to `/config/custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.27.0`). Firmware stays at **0.26.5**: nothing to flash. Hard refresh the Editor (Ctrl/Cmd+Shift+R) the first time, and repeat the steps on your phone. Have at least two Dashboards besides Home, with some Tiles that have a Nickname, colour and icon.

- [x] **Card:** above the Tiles each Dashboard has a `Dashboard` card with Name, Layout and Room, and `Save details`, `Move up`, `Move down` and `Remove…` buttons. Home has no Room box (it says why), no `Remove…`, and no `Move up` or `Move down`.
- [x] **Rename:** change the name and `Save details`: the tab and the Panel's Dashboard bar show the new name; the Tiles are as before.
- [x] **Blank name:** clear the name and `Save details`: `Give the Dashboard a name.` shows under the box and nothing changes.
- [x] **Room:** the box is `Room (HA Area)` and its top choice `No auto-Room switching (Std Dashboard)`. Choose a Room (your Home Assistant areas) and `Save details`; carry the Panel to that Room (or change the Room sensor) and the Dashboard shows after 5 s without touch. Choose the top choice and save: the link is gone.
- [x] **Layout:** the Layout box is a button showing the Layout as small boxes; clicking it opens a grid of the eight Layouts (hover shows the name, arrow keys and Escape work). Change a Dashboard with four Tiles set to the stacked one and `Save details`: the Panel shows the new Layout with Tiles 1 and 2 keeping their entity, Nickname, colour and icon. Change back to four Tiles: Tiles 3 and 4 come back empty (`Not set`).
- [x] **Unsaved Tile edits:** type a Nickname without saving, then change the Layout: the page asks before discarding the unsaved Tile edits; Cancel keeps everything.
- [x] **Reorder:** `Move down` on a Dashboard that is not last, and `Move up`: the tab order and the Panel's Dashboard bar (swipe order) follow. `Move up` is disabled for the Dashboard right after Home, `Move down` for the last one.
- [x] **Add:** `+ Add` opens a form with a name (Dashboard N), Layout and Room; `Add` creates it with every Tile `Not set`, selects it, and you can set its Tiles and Save. With 8 Dashboards the `+ Add` tab is gone.
- [x] **Remove:** `Remove…` asks `Remove <name> and its Tiles?`; `Cancel` keeps it; `Remove` deletes it and the Panel's Dashboard bar drops it.
- [x] **Other Dashboards keep their edits:** with unsaved Tile edits on Dashboard B, rename or move Dashboard A: B still shows its edits and the unsaved dot.
- [x] **Configure:** Settings, Devices, ESP Touch Panel, Configure: the menu has only Weather, Room source and Voice list; saving one of them keeps the Dashboards.
- [x] **Phone:** the card, its buttons and the add form fit the screen and can be tapped.
- [x] Record anything odd (a button in the wrong state, an error shown against the wrong box, a tab order that does not match the Panel).

## Touch Panel Editor: settings for the whole home; done 2026-12-18, integration 0.28.4, firmware 0.26.5

Install **integration 0.28.0** (copy `custom_components/esp_touch_panel/` to `/config/custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.28.0`). Firmware stays at **0.26.5**: nothing to flash. Hard refresh the Editor (Ctrl/Cmd+Shift+R) the first time, and repeat the steps on your phone. Have a weather entity, the Room area sensor and two to-do lists.

- [x] **Settings button:** the header has a pill at the top right with a cog and the word Settings; it opens `Settings for the whole home` with Weather entity, Room source and Voice list, each with the entity picker showing what you had saved in Configure; the pill again (or `Back to Dashboards`) returns to the Dashboards with their edits kept.
- [x] **Pickers:** each picker offers only its kind of entity (weather, sensor, to-do).
- [x] **Weather:** choose a weather entity and `Save settings`: the Panel's Status bar shows its condition and temperature. Clear it and save: they go.
- [x] **Room source:** choose the Room sensor and save; carry the Panel between Rooms and the Dashboard follows. Clear it and save: Room switching is off.
- [x] **Voice list:** choose the first to-do list and save: it has the Assist name `list` and is exposed (Settings, Voice assistants). Change to the second: only the second has them. Clear: the integration's alias and exposure are gone.
- [x] **Clash:** give another to-do list the alias `list` yourself, then choose a different list: the Voice list box shows `... already has the name "list" ...` naming that entity, and nothing changed.
- [x] **Cue:** changing a picker shows `Unsaved changes` and enables Save; after saving it shows `Saved.`.
- [x] **Dashboards kept:** after saving settings, the Dashboards and Tiles are as before.
- [x] **Configure:** Settings, Devices, ESP Touch Panel, Configure shows only a line pointing to the Touch Panel Editor; Submit changes nothing.
- [x] **Phone:** the gear, the pickers and Save fit the screen and can be tapped.
- [x] Record anything odd.

## Wider timer vocabulary and timers doc; done 2026-12-18, integration 0.28.4, firmware 0.26.5

**No firmware or integration version needs installing:** neither part changes (integration stays 0.28.4, firmware 0.26.5). Copy `custom_sentences/en/timers.yaml` to `/config/custom_sentences/en/timers.yaml` in Home Assistant and reload Assist (Developer tools, Actions, `conversation.reload`). Say each request to the Panel by voice.

- [x] **Create:** "create a six minute egg timer": the Timer tile shows a countdown from 6:00 named `egg`, with no slow conversation agent involved.
- [x] **Stop:** with that one timer running, "stop the timer": it is cancelled and the Tile clears.
- [x] **Named:** start "make a ten minute pizza timer", then "delete the pizza timer": it is cancelled.
- [x] **Not found:** "delete the pizza timer" with no pizza timer says Home Assistant's not-found answer, not an Ollama reply.
- [x] **No match falls through:** a request such as "what is the capital of France" still goes to the conversation agent.
- [x] **Alert:** with a finished-timer alert showing, no spoken phrase dismisses it; touching does.
- [x] Read `docs/timers.md` once: the setup steps work as written and the links open.
- [x] Record anything odd.

## V1 acceptance checklist (the finished Panel, run once)

Run this once on the finished Panel from the personal computer, instead of re-reading the per-feature checklists above (they stay as history). Install the pair being accepted:

- **Firmware 0.26.5** (boot log `ESP Touch Panel firmware 0.26.5`). Copy all of `firmware/components/` to `/config/esphome/components/` first, so no component is stale, and make sure the secrets include `esp_touch_panel__encryption_key` (see `docs/flashing.md`).
- **Integration 0.28.4** (copy `custom_components/esp_touch_panel/` to `/config/custom_components/esp_touch_panel/`, restart Home Assistant; the log says `ESP Touch Panel integration 0.28.4`). Hard refresh the Touch Panel Editor (Ctrl/Cmd+Shift+R) the first time.
- **Proxy firmware 0.1.0** on the second Room's Bluetooth proxy, and the two custom sentence files from `docs/timers.md` and `docs/voice-list.md` in `/config/custom_sentences/en/`.

If a later change bumps either version before you run this, install the current pair instead and write the versions you used beside the date in the results. Set up first: two Dashboards besides Home each linked to one of two proxy Rooms (`docs/rooms.md`), a weather entity, two to-do lists, a Timer tile and a List tile on Dashboards, some Tiles with a Nickname, colour and icon, and an Assist pipeline on the Panel. Keep the Device Builder **Logs** view open for the whole pass and save the log. Where a box says "say what you saw", write down the number or the log line.

**Safe area and touch**

- [x] **Corners:** nothing in the Status bar is clipped at either top corner, and on a four-Tile Dashboard no Tile corner is clipped at either bottom corner. Also look at the Dashboard bar and a Detail view (back button top left, bottom row of buttons): clear of the rounded corners.
- [x] **Bottom edge:** tap the very bottom edge at the left, centre and right, as low as you can. Say what you saw: the `touch x=... y=...` lines and the highest y that registered (479 is the last row). Result (2026-12-21): the bottom-right tap reached y=479, the last row, so touch works along the whole bottom edge.
- [x] **Touch everywhere:** a tap on each Tile of a four-Tile Dashboard toggles it, a swipe left and right changes Dashboard, and a swipe down from the top opens Quick settings.

**Battery**

- [x] **Discharging:** on battery (USB out) there is no yellow bolt, the number has no % sign, `usb=0 charging=0` is in the log, and the percentage matches roughly with `vbat`. Say what you saw: the percentage and `vbat`.
- [x] **Charging:** plug USB in: the bolt shows within about 10 seconds and the log says `usb=1` (and `charging=1` until full). Home Assistant's device page shows Battery, Battery voltage, Battery charging and USB power agreeing with the screen.
- [x] **Low:** below 15% the battery and its number are red (watch for it on a discharge, or note that it was not reached).

**Offline and reconnect**

- [x] **Home Assistant stopped:** stop Home Assistant. Within a few seconds the Tiles are greyed with a warning icon left of the clock, and tapping a Tile does nothing. Restart it: without touching the Panel it un-greys with current state and taps work.
- [x] **Changed while offline:** change a light while Home Assistant is down, then bring it back: the Tile shows the new state.
- [x] **Panel reboot:** reset the Panel with Home Assistant running: it recovers to the right Layout, Dashboards, Nicknames, colours, icons and Timer and List tiles with no manual step. Say what you saw: the boot banner and how long it took to be usable.

**Room switching, Pinned and Home**

- [x] **Walk between the two proxy Rooms:** the Status bar names the new Room straight away and the Dashboard changes about 5 seconds later, to the one linked to that Room, while Bluetooth runs beside everything else. Say what you saw: how long Bermuda took to notice.
- [x] **Touch holds it:** change Room, then touch every few seconds: the Dashboard does not change until 5 seconds after the last touch.
- [x] **Pinned:** tap the pin icon (it turns amber), change Room: the Dashboard stays. Tap it again (grey): the next change of Room switches.
- [x] **Fallback to Home:** with no Room detected (carry the Panel out of range, or set the Room sensor to `not_home`) the Home Dashboard shows after 5 seconds and the Status bar says `Home`.

**Voice: tap, key and wake word**

- [x] **By tap:** tap the Status bar (or a gap between Tiles): the Listening screen comes up, "turn on the <light>" works, the spoken answer plays, the Dashboard returns about 2 seconds after. Tapping a Tile still toggles it and does not start voice.
- [x] **By key:** on an awake Panel the key starts one request (not two). On a sleeping Panel the key only wakes it.
- [x] **By wake word:** with USB in, say "okay nabu" then a request: it works, and works again straight afterwards.
- [x] **Stopping:** tap the Listening screen while listening, thinking and speaking: each time voice stops at once and the Dashboard returns.
- [x] **Mic mute:** Quick settings `Mic on` to `Mic muted`: the Status bar mic is a red mic-off, tapping the Status bar and the key do nothing, and the wake word does nothing. Unmute: voice works again.

**Wake word only while charging**

- [x] **On battery:** unplug USB: within a few seconds the Status bar mic becomes a grey mic-off, saying "okay nabu" does nothing, and a tap or the key still starts voice.
- [x] **Charging again:** plug in three times, unplugging in between: each time the icon and the behaviour follow within a few seconds with no restart (no `CRASH DETECTED ON PREVIOUS BOOT`, uptime keeps going).

**Timers**

- [x] **Set and count down:** by voice "set a pasta timer for 5 minutes": the reply is spoken and the Timer tile shows `Pasta` counting down every second. A second timer lists soonest first.
- [x] **Cancel:** "cancel the pasta timer" removes its line within a second; cancelling the last shows `No timers`.
- [x] **Finish:** set a 10 second timer: the chime plays and the whole screen goes dark red with an alarm icon and the timer's name. Touching ends it, and it is gone from the Tile. The alert shows over a Detail view, Quick settings and a sleeping screen.

**The list**

- [x] **Tick:** the List tile shows the list's name and up to three open items. Tap it and tick a row: it disappears within a second and Home Assistant marks it done.
- [x] **By voice:** say "put milk on the list": it is added, and appears on the Tile and the open list view within a couple of seconds.

**Screen power and Quick settings**

- [x] **Dim and sleep:** leave the Panel alone: the screen dims after about 30 seconds and goes dark after 2 minutes. Say what you saw: the times from the log's `power: state=N` lines.
- [x] **Waking:** a touch on the dark screen wakes it and does not press the Tile under the finger, the key wakes it, and picking the Panel up wakes it (`Picked up: waking`).
- [x] **Quick settings:** a swipe down from the top opens the strip: the brightness slider changes the brightness live and the setting survives a reboot; Sleep turns the screen off at once; the volume slider changes the speaker volume; tapping outside closes it; it closes by itself when the Panel dims.

**Music with ducking**

- [x] **Music plays:** start a track from Music Assistant on the Panel (Sendspin): it plays, and pause, resume, next and volume work from Music Assistant and from Home Assistant. Touch and swiping stay smooth.
- [x] **Ducking:** while it plays, press the key and ask for something: the music drops to almost silent while the Listening screen is up and returns to its level afterwards, with no hiss from the amplifier. Do this a few times; say what you saw about recognition (how many of the requests were understood).

**Screenshot during voice**

- [x] **No crash:** open the `Screenshot` entity's view (it refreshes about every 2 seconds) and make a dozen voice requests, one while music plays. No restart, the picture keeps updating, no picture is taken while the Listening screen is up, and no reply is clipped (no `Cannot receive audio, buffer is full`). Say what you saw: any `Not enough free memory for the JPEG` lines.

**Touch Panel Editor (each change seen on the Panel without a reflash or restart)**

- [x] **Nickname:** open the Editor (sidebar), give a Tile the Nickname `Ceiling` and save: within a second the Panel's Tile reads `Ceiling`. Clear it: the entity's name is back.
- [x] **Colour:** pick a colour for a switchable Tile and save: the Panel's Tile fills with it while on and is grey when off. On a never-on Tile (Timer tile, List tile, sensor) it fills always. Clear: back to amber while on and grey when off.
- [x] **Icon:** pick an icon and save: it shows centred at the top of the Tile with the text below. Clear: no icon.
- [x] **Add a Dashboard:** `+ Add` a Dashboard with a name, Layout and Room, set a Tile and save: the Panel's Dashboard bar shows it and it follows its Room.
- [x] **Reorder:** `Move down` and `Move up`: the tab order and the Panel's swipe order follow.
- [x] **Remove:** `Remove…` and confirm: the Dashboard is gone from the Panel's bar.
- [x] **Settings for the whole home:** open the Settings pill. Choose a Weather entity and save: the Status bar shows its condition and temperature. Choose the Room source and save: Room switching follows. Choose a Voice list and save: it has the Assist name `list` and "put milk on the list" goes to it.
- [x] **Survives:** reboot the Panel, then restart Home Assistant: every Editor change is still on the Panel with no manual step.

**60 minute run (everything on)**

Set-up:

1. Panel on **USB power** with the cable in for the whole run.
2. **Wi-Fi logging** in the Device Builder Logs view, started from reset (so the boot lines and the `heap:` reports are there), left open and saved at the end.
3. **Bluetooth proxies on** (both), Bermuda tracking the Panel, and the Panel's Room sensor chosen.
4. **Wake word on** (dropdown on okay nabu, mic not muted).
5. **Music** playing from Music Assistant for part of the hour, and **voice** used a few times, by wake word and by tap, some while music plays.
6. A **timer running** across at least one of the five-minute reports, including one that finishes and is dismissed.
7. The `Screenshot` entity's view open for at least part of the hour.
8. An **Editor change mid-run** (for example a Nickname or colour on a Tile at about minute 30), seen on the Panel without a reflash.
9. Do not unplug, reset or restart anything else during the hour.

Return the log as text only: the whole log from reset, or at least the boot banner, every `heap:` line (the `[every 5 min]` reports, plus `[t+20s]` and `[t+60s]`), every `voice: stage=...` line, and any warning or error line. Check it first and remove anything you consider sensitive (see Round trip above).

Pass criteria, all of them:

- [x] **No restart:** one boot banner only; uptime ran for the full 60 minutes.
- [x] **No crash marker:** no `CRASH DETECTED ON PREVIOUS BOOT` in the log.
- [x] **No error lines:** no `[E]` lines in the run (a `[W]` such as `lvgl took a long time` is recorded but is not a failure, and so is `Cannot receive audio, buffer is full` if no reply was heard clipped).
- [x] **No downward heap trend:** the `internal: free=` value at the `[every 5 min]` reports does not trend down across the hour (it varies with use; a steady slide is a leak).
- [x] **Lowest internal free recorded:** say what you saw: the lowest `internal: free=` and the lowest `min_free=` in the run, and the PSRAM `free=` at the end. They go into `docs/hardware.md` beside the earlier figures (87 to 99 KB at report time and 39.8 KB lowest in the 30 minute run; about 54.5 KB lowest while a reply plays).

Result (2026-12-21, owner log): all five criteria met. Lowest `internal free` at a report 77,100 bytes (music playing); lowest `min_free` 32,924 bytes; PSRAM free 6,018,224 bytes at the end. Two `Cannot receive audio, buffer is full` lines, both replies heard in full. Odd: Screenshot captures took 400 to 1000 ms and the wake word's ring buffer was reset twice when music started. Figures are in `docs/hardware.md`.

Record anything odd (a screen that stalled, a tap that missed, a Room that flapped, a reply that was clipped).

## Install from the repository checklist

**Install firmware 1.0.0 and integration 1.0.0** (proxy firmware 0.1.1 is unchanged). This checks the new way of installing, not the Panel's features (the v1 acceptance checklist above did that). Do it once the repository is public, before cutting the `1.0.0` release.

Before you start: in your clone, for this test replace the release `1.0.0` with `main` in both places in each stub (the `@` and the `ref:`), so you test what is on the branch. ESPHome keeps a fetched branch for a day: if you changed the repository since, use the Device Builder's **Clean Build Files**.

**Integration through HACS**

- [ ] **Add it:** in Home Assistant, HACS (or the Marketplace), "Add from a GitHub link" or Custom repositories, paste the repository's address, type Integration. It is found and offers an install. Say what version it shows.
- [ ] **Install and restart:** install it, restart Home Assistant. The log says `ESP Touch Panel integration 1.0.0`. (Until the `1.0.0` release exists, HACS may offer the default branch, which also reads 1.0.0.)
- [ ] **Sentences installed:** `/config/custom_sentences/en/` now holds `timers.yaml` and `voice_list.yaml`, each starting with `# Managed by ESP Touch Panel`. (If you copied them by hand earlier, delete those first so the integration can manage them.) Say "create a six minute timer" to the Panel: the Timer tile counts down.
- [ ] **Changed file is not overwritten:** delete the first line of `timers.yaml`, restart Home Assistant: the file is unchanged. Put the line back or delete the file and restart to get the managed copy again.
- [ ] **Removal:** remove the integration's entry and the two managed files are gone (do this last, then add the Panel again).

**Firmware through the stub**

- [ ] **Compiles from the repository:** with the secrets in place and your old copies of `esp_touch_panel.yaml` and `components/` out of the ESPHome folder, install the stub. It builds (the first build fetches the repository and the fonts), with no "component not found" error.
- [ ] **Boots the right firmware:** the boot log's first line says `ESP Touch Panel firmware 1.0.0`, and the Panel behaves as before: the Dashboard with its Tiles, a tap, a voice request.
- [ ] **Proxy stub:** install `ble-proxy.yaml` the same way on the proxy (or a spare ESP32); its boot log says `Bluetooth proxy firmware 0.1.1`.

Put the stubs back to the release (`@1.0.0`, `ref: 1.0.0`) before tagging.

## Running the automated tests

```bash
python3.13 -m venv .venv && .venv/bin/pip install pytest-homeassistant-custom-component hassil==3.5.0
.venv/bin/pytest
# Firmware config check needs ESPHome in its own venv (its pins conflict with Home Assistant's):
python3.13 -m venv .venv-esphome && .venv-esphome/bin/pip install esphome
cp firmware/secrets.example.yaml firmware/secrets.yaml   # use a real base64 api_key
.venv-esphome/bin/esphome config firmware/esp_touch_panel.yaml
```

The battery conversion tests (`tests/firmware`) compile a small C++ program and need `c++`, `g++` or `clang++`.
