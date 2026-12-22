Status: ready-for-agent

# ESP Touch Panel v1

Vocabulary follows `GLOSSARY.md`. Decisions already recorded in ADR 0001 (the integration pushes state to the Panel) and ADR 0002 (room detection via Bermuda) are not reopened here. Measured facts about the board are in `docs/hardware.md`; the push-link prototype results are on the `prototype/push-link` branch.

## Problem Statement

I want a small battery-powered touch and voice device that I can carry around my home. It should show Home Assistant controls I choose, on a screen I can tap, and let me talk to Home Assistant by voice. I want to build its Dashboards inside Home Assistant by picking entities, not by writing device firmware. Because it moves between rooms, it should show the Dashboard for the Room I am in without my having to swap screens. Today I have the hardware (a Waveshare ESP32-S3 touch AMOLED board) and nothing that does this: ready-made voice satellites have no touch Dashboards, and ESPHome touch displays need a firmware change for every layout edit.

## Solution

An ESP Touch Panel product made of two parts that talk over the ESPHome native API:

- **Panel firmware** (ESPHome, ESP-IDF, LVGL): a generic Tile renderer. It draws a Status bar at the top, a 2×2 grid of Cells for Tiles in the middle, and a Dashboard bar at the bottom. It reports taps and device events upward, and plays and listens for voice. It never knows entity IDs.
- **`esp_touch_panel` Home Assistant integration**: owns each Panel's Dashboards and Layouts, which I edit in Home Assistant. It watches the chosen entities, pushes compact Tile state to the Panel, and turns taps into service calls. It also decides which Dashboard to show from the Panel's detected Room.

The Panel works offline-gracefully, saves battery by only listening for the wake word while charging, shows a battery indicator, switches Dashboards by Room, runs Assist voice locally (Whisper, Piper, built-in intents), and includes Timer and List tiles.

## User Stories

### Dashboards and Layouts

1. As the owner, I want to create Dashboards for my Panel inside Home Assistant, so that I never edit firmware to change what the screen shows.
2. As the owner, I want to choose a Layout for each Dashboard from a set of presets, so that I can fit the controls I want on a small screen.
3. As the owner, I want a Layout of four 1×1 Tiles, so that I get four quick controls on one screen.
4. As the owner, I want a Layout of two Tiles side by side (each one Cell wide and two tall), so that I get two bigger controls.
5. As the owner, I want a Layout of two Tiles stacked (each two Cells wide and one tall), so that I get two wide controls.
6. As the owner, I want a Layout with one two-Cell Tile beside two 1×1 Tiles, in either orientation, so that I can emphasise one control.
7. As the owner, I want a Layout with a single Tile taking all four Cells, so that one control can fill the screen.
8. As the owner, I want to pick the entity for each Tile from entity pickers in Home Assistant, so that I never type entity IDs by hand.
9. As the owner, I want Layout and Tile changes to appear on the Panel without reflashing it, so that editing is quick.
10. As the owner, I want up to 8 Dashboards, so that I have room for several Rooms and uses.
11. As the owner, I want a Home dashboard that always exists and is always first, so that the Panel has a sensible default.
12. As the owner, I want to name each Dashboard, so that I can tell them apart in Home Assistant.
13. As the owner, I want to link a Dashboard to a Room, so that it appears automatically when I walk into that Room.
14. As the owner, I want my Dashboard configuration to survive Panel reboots and Home Assistant restarts, so that I do not rebuild it.
15. As the owner, I want the Panel to be registered as a device in Home Assistant, so that I can add a second Panel later without redesign.

### Tiles

16. As a user, I want a toggle Tile for lights and switches that changes colour between on and off, so that I can see and change state at a glance.
17. As a user, I want a single tap on a toggle Tile to switch the entity, so that common actions are one touch.
18. As a user, I want a sensor Tile showing a value and its label, so that I can see readings such as temperature.
19. As a user, I want a scene or script Tile that runs it on tap, so that I can trigger routines.
20. As a user, I want to stream music from Music Assistant to the Panel and hear it from its own speaker, so that I need no other media player.
21. As a user, I want a climate Tile that opens a Detail view to control heating (setpoint and mode), so that I can adjust the heating without cluttering the grid.
22. As a user, I want a media player Tile that opens a Detail view showing the album art of what is playing, with playback and volume controls, so that I can control music from the Panel.
23. As a user, I want a weather Tile that opens a Detail view with the forecast, so that I can check the weather.
24. As a user, I want a Timer Tile showing the countdowns of timers I set by voice, so that I can see how long is left.
25. As a user, I want a List Tile showing a Home Assistant to-do list such as the shopping list, so that I can see what is on it.
26. As a user, I want to open the List Tile and tick items off by touch, so that I can shop with the Panel in hand.
27. As a user, I want a Detail view to have a clear way back to the Dashboard, so that I never feel stuck.
28. As a user, I want a Tile that has no entity or an unavailable entity to show that clearly, so that I know why it does not respond.
29. As a user, I want the Tile state to update when something else changes the entity (another switch, an automation), so that the Panel stays truthful.

### Status bar, battery and screen

30. As a user, I want a Status bar showing the current Room, the time, weather and temperature, Wi-Fi, mic state and battery, so that Panel-wide information is always visible.
31. As a user, I want the battery shown as a percentage with a charging bolt while charging, so that I know when to charge it.
32. As a user, I want the battery indicator to turn red below 15%, so that low battery is hard to miss.
33. As a user, I want Status bar text and icons to stay inside the Safe area, so that the rounded screen corners never hide them.
34. As a user, I want the screen to dim after 30 seconds without touch and sleep after 2 minutes, so that the battery lasts.
35. As a user, I want the screen to wake on a touch or a key press, so that I can use it quickly.
36. As a user, I want the screen to wake when I pick the Panel up, so that it is ready when I reach for it.
37. As a user, I want Quick settings by swiping down from the top edge, with brightness, mic mute and sleep, so that I can adjust the Panel without leaving the Dashboard.

### Navigation and rooms

38. As a user, I want to swipe left and right between Dashboards, so that navigation feels like a phone.
39. As a user, I want the Dashboard bar to show how many Dashboards there are and which is current, so that I know where I am.
40. As a user, I want the Panel to switch to the Dashboard for my Room when I move rooms, so that the controls follow me.
41. As a user, I want that switch to wait until I have not touched the screen for about 5 seconds, so that the screen never changes under my finger.
42. As a user, I want to Pin the current Dashboard with a tap on a pin icon, so that moving does not switch it while I am using it.
43. As a user, I want the Panel to show the Home dashboard when it cannot tell which Room I am in, so that the screen is never blank or wrong.
44. As the owner, I want Room detection to need only my existing Bluetooth proxies and no beacons, so that I buy little hardware.
45. As the owner, I want the Panel to advertise itself over Bluetooth only, with Home Assistant working out the Room, so that the Panel's battery is protected.

### Voice

46. As a user, I want to speak to the Panel and have Assist handle my request using my local pipeline, so that voice works without the cloud.
47. As a user, I want the wake word to listen only while the Panel is charging, so that the battery is not drained.
48. As a user, I want to start voice by tapping the screen or pressing the key when on battery, so that voice still works away from the charger.
49. As a user, I want a small mic icon in the Status bar showing whether the wake word is enabled, with a mic-off icon on battery, so that I know whether to speak or tap.
50. As a user, I want the whole screen to show a big Listening screen icon once voice starts, so that I know the Panel heard me.
51. As a user, I want the Listening screen to change through listening, thinking and speaking, so that I know what stage it is at.
52. As a user, I want the Listening screen to show an error icon if Home Assistant does not respond, so that I know the request failed.
53. As a user, I want the screen to return to the Dashboard about 2 seconds after the reply ends, so that I am back where I was.
54. As a user, I want to tap the Listening screen to cancel, so that I can stop an unwanted request.
55. As the owner, I want to pick the wake word from the stock open wake word models in Home Assistant, defaulting to "okay nabu", so that I can choose what suits my household.
56. As a user, I want to set timers by voice and see them on the Timer Tile, so that I can track cooking and reminders.
57. As a user, I want a finished timer to play a chime and show a full-screen alert on whatever Dashboard I am on until I touch it, so that I notice it.
58. As a user, I want to add items to my shopping list by voice and see them on the List Tile, so that I do not need an on-screen keyboard.

### Offline, reliability and operations

59. As a user, I want the Panel to keep showing the last known state, greyed out, with an offline icon when Home Assistant is unreachable, so that I know the information may be stale.
60. As a user, I want taps to be disabled while offline, so that I do not believe a control worked when it did not.
61. As a user, I want the Panel to reconnect by itself and refresh every Tile when Home Assistant returns, so that nothing needs resetting.
62. As the owner, I want the integration to resend the full Layout and current state every time the Panel connects, so that a Panel reboot never leaves a blank or stale screen.
63. As the owner, I want to build and flash the Panel with the ESPHome Device Builder, with a first install over USB from the browser and updates over Wi-Fi after, so that setup is easy.
64. As the owner, I want to test new firmware from a personal computer and bring back only log text, so that I can develop without the Panel needing to touch my development machine.
65. As the owner, I want diagnostic logging and a periodic health report on the Panel, so that remote testing finds problems quickly.

## Implementation Decisions

### Architecture

- Two deliverables: the Panel firmware and the `esp_touch_panel` Home Assistant integration. The integration is the single owner of Dashboards, Layouts and room logic; the firmware is a generic renderer (ADR 0001).
- The Panel never holds entity IDs. The integration watches entities, pushes compact Tile state, and receives tap and ack events, which it converts into service calls.
- Transport is the ESPHome native API using user-defined actions on the Panel for pushes, and Home Assistant actions from the Panel for taps and acks. The Panel keeps no Layout across a reboot, so the integration resends it on every connect.
- The Panel is its own device entry in the integration (one Panel in v1, multi-Panel ready).
- Firmware: ESPHome 2026.11.x (minimum 2026.10), ESP-IDF, LVGL, PSRAM enabled, the board's ESPHome display preset, the native touch driver. Voice and Bluetooth are added in later steps because memory is the known risk.

### Push protocol (from the prototype, trimmed)

The prototype's contract for pushing one Tile is: Tile index, label, value text, an on/off flag, and a sequence number that the Panel acks back. A second action accepts a whole-Layout blob and acks its length. Taps come back as an event carrying the Tile number. In the real design this grows into Layout, Dashboard and state messages, but the ack-by-sequence pattern and one action per concern stay. One caution from the prototype build: an action input must not be named `on`, because YAML reads it as true and the generated code fails; use a name such as `is_on`.

### Measured behaviour the design relies on (prototype, 2026-11-27)

- A single Tile update round-trips in about 10 ms when traffic is flowing and 50 to 90 ms after idle gaps, consistent with Wi-Fi power saving.
- 200 back-to-back updates were all applied at about 70 per second; do not stream continuously changing values.
- Messages up to 32 KB were accepted (upper limit not found); a tap to an applied answer took about 20 to 25 ms.
- The Panel took about 5 seconds to boot and accept its first push after a reset.

### Screen model

- 480×480 AMOLED. A Status bar of about 40 px at the top, a Dashboard bar of about 40 px at the bottom, and a 2×2 grid of Cells (about 228×192 each) between them.
- Layout presets: four 1×1; two side by side; two stacked; one two-Cell plus two 1×1 in both orientations; one four-Cell.
- Safe area: the display's rounded corners clip content. Status bar text is inset from the left and right edges (currently 44 px, to tune on device), and bottom-corner clipping of the Dashboard bar and bottom Tiles must be checked.
- Colour tokens, fonts and exact styling are design details to be settled while building; Tile state colours must show on/off clearly.

### Tile types and interactions

- v1 types: toggle, sensor, scene or script, climate, media player, weather, Timer, List.
- A single tap acts on toggle and scene or script Tiles. Climate, media player and weather open a Detail view on tap. A List Tile opens a Detail view where items are ticked off. A sensor Tile does nothing on tap in v1.
- Gestures: tap a Tile; swipe left or right between Dashboards; swipe down from the top edge for Quick settings (brightness, mic mute, sleep).
- Dim after 30 seconds idle, sleep after 2 minutes; wake on touch or key, and on pickup if the motion sensor is usable (ESPHome supports the QMI8658).

### Dashboards, navigation and rooms

- Up to 8 Dashboards, the Home dashboard always first. The Dashboard bar shows position as dots, like a phone.
- Room detection: the Panel advertises an iBeacon; Bermuda with two ESPHome Bluetooth proxies (to start) estimates the Room (ADR 0002). Each Dashboard can be linked to a Room. When the Room changes, switch Dashboards after about 5 seconds without touch unless the current Dashboard is Pinned; with no Room detected, show the Home dashboard.
- Configuration lives in Home Assistant settings screens (an options flow with layout presets and entity pickers). A custom visual editor is deferred. If the settings screens prove too fiddly, a custom panel is the fallback; revisit when the integration's configuration ticket is done.

### Voice

- Local pipeline (Whisper for speech to text, Piper for text to speech, built-in Assist intents). A cloud or LLM agent is a later fallback, out of v1.
- The wake word runs only while charging. On battery, tapping the screen or pressing the key starts voice. A Status bar mic icon shows wake word enabled, and a mic-off icon when it is not.
- The wake word defaults to "okay nabu"; all stock open wake word models are included in the firmware and chosen from a dropdown on the device in Home Assistant.
- The Listening screen is a full-screen icon (listening, thinking, speaking, error). It returns to the Dashboard about 2 seconds after the reply ends and can be cancelled with a tap. No reply text on screen.
- Timers set by voice appear on the Timer Tile and fire a chime and full-screen alert until touched. The shopping list is a Home Assistant to-do list; items are added by voice and ticked by touch.

### Battery

- AXP2101 is not in core ESPHome, so a small custom component for this repo reads battery percentage, charging state and voltage from the chip's registers, with a voltage-curve fallback because the chip's percentage can misreport on Waveshare AMOLED boards. Whether the chip needs explicit power-rail setup on this board is unverified.
- The Status bar shows percentage, a charging bolt while charging, and turns red below 15%.

### Offline behaviour

- When Home Assistant is unreachable the Panel shows the last known state greyed out with an offline icon in the Status bar, disables taps, and reconnects automatically. On reconnect the integration resends the full Layout and state.

### Build, flash and test workflow

- Build with the ESPHome Device Builder add-on. First flash over USB from the browser, then updates over Wi-Fi. The development computer is locked down and cannot be assumed to reach the Panel over USB, so testing runs on a personal computer and reports back with log text (see the testing workflow document).

## Testing Decisions

A good test checks external behaviour at a seam: given inputs, what messages go out, what calls are made, what the user observes. It does not assert on internal structure.

### Seam 1: the Panel protocol (primary, automated)

- The integration is tested against a fake Panel that speaks the same contract as the real one (receives pushes, sends taps and acks, connects and drops), with fake Home Assistant entities from Home Assistant's own test tooling.
- Covered by this seam: Layout and Tile state pushed for a given Dashboard configuration; taps becoming the correct service calls; entity changes reaching the Panel; full resend on every connect; Room to Dashboard switching including the 5-second no-touch delay, Pin, and Home dashboard fallback; the offline and reconnect behaviour; Timer and List data; the 8-Dashboard limit and Layout validation.

### Seam 2: on-device acceptance (hardware, run by the owner)

- The prototype harness grows into a scripted acceptance checklist run against a real Panel from a personal computer, with the results returned as log text.
- Covered by this seam: Tiles rendering inside the Safe area; touch landing on the right Tile including the bottom edge; battery percentage and charging; Listening screen stages; wake word only while charging; Bluetooth beacon, LVGL and voice together within memory; screen dim and sleep.

### Cheap checks that run without hardware

- ESPHome config validation of the firmware on every change.
- The battery conversion (register values to percentage and charging state, with the fallback curve) tested as a pure function.

### Prior art

- The push-link prototype harness and its recorded results; the first-boot log checklist in the testing workflow document. There is no existing automated test code in the repository.

## Out of Scope

- An on-screen keyboard.
- Custom wake word models (stock models only).
- A visual drag-and-drop Layout editor (settings screens first).
- Cloud or LLM conversation agents.
- Cameras, graphs and live-streaming values on Tiles.
- More than one Panel in active use (the design allows it; v1 is tested with one).
- Automated tests of LVGL drawing; the acceptance checklist covers rendering.
- Custom beacons or the Panel scanning for beacons.

## Further Notes

- Unverified and to settle by testing: Wi-Fi power saving versus battery (the 50 to 90 ms idle latency); the internal-RAM cost of large single-message pushes (the heap figure logged in the prototype includes PSRAM); bottom-edge touch coverage; whether Bluetooth, LVGL, voice and wake word fit in RAM together; the microphone-to-channel mapping on the audio chip; whether the battery chip needs rail setup; five pins taken from the wiki only.
- Reference material: `docs/hardware.md` (pins, addresses, verified behaviour), `docs/flashing.md`, `docs/testing.md`, `GLOSSARY.md`, ADR 0001 and ADR 0002.
- Build order intent: firmware bring-up (done), push link (done, prototype), integration with real Layouts and Detail views, voice, battery readout and room detection. Tickets should be tracer-bullet slices through both the firmware and the integration, with voice and Bluetooth last because memory is the main risk.
