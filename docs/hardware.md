# Hardware notes: Waveshare ESP32-S3-Touch-AMOLED-2.16

Checked against the vendor source (repo `waveshareteam/ESP32-S3-Touch-AMOLED-2.16` and its BSP) and esphome.io. Items marked **wiki only** come from the vendor's wiki and were not read in code; see "Original unverified list" at the end for what each open item came to. The vendor source was read through a summarising fetch tool, so spot-check raw files before relying on exact constants.

## Pins

| Function | GPIO | Status |
|---|---|---|
| I2C SDA / SCL | 15 / 14 | verified |
| LCD QSPI SIO0-3 | 4, 5, 6, 7 | verified |
| LCD SCLK / CS / RESET | 38 / 12 / 39 | verified |
| Touch INT / RESET | 11 / 40 | verified |
| I2S MCLK / BCLK / LRCK | 42 / 9 / 45 | verified |
| I2S out (ES8311) / in (ES7210) | 8 / 10 | verified |
| Speaker amp enable (PA_CTRL) | 46, active high | verified |
| SD CMD / CLK / D0 | 1 / 2 / 3 (1-bit SDMMC) | verified |
| SD CS | 41 | wiki only |
| IMU INT1 / INT2 | 17 / 21 | wiki only |
| RTC INT | 13 | wiki only |
| User key | 18 | proved by use (wakes, starts voice) |
| BOOT | 0 | consistent |
| USB D- / D+ | 19 / 20 | wiki |

No numeric discrepancy between the wiki and vendor code.

## I2C addresses

| Device | Address | Status |
|---|---|---|
| AXP2101 | 0x34 | verified |
| ES8311 | 0x18 | verified |
| ES7210 | 0x40 | verified |
| QMI8658 | 0x6B | verified |
| PCF85063 | 0x51 | verified (library constant) |
| CST9220 touch | 0x5A | verified on hardware (chip ID 0x9220, project ID 0x542F) |

## Display and touch

- CO5300, 480x480, QSPI, no offsets in vendor code. ESPHome `mipi_spi` has a board preset, `WAVESHARE-ESP32-S3-TOUCH-AMOLED-2.16` (ESPHome 2026.6+).
- Brightness is command 0x51. Default rotation 0xA0.
- Flush areas must start on even and end on odd coordinates; the vendor code rounds them.
- Touch: ESPHome `cst9220` platform (2026.7+, long-press fix 2026.10+).

## Verified on hardware (first boot, ESPHome 2026.11.1, 2026-11-27)

- The `WAVESHARE-ESP32-S3-TOUCH-AMOLED-2.16` preset initialises the display with no offsets or rotation settings; 40 MHz quad SPI, rotation 0.
- All six I2C devices respond: 0x18, 0x34, 0x40, 0x51, 0x5A, 0x6B. I2C ran at ESPHome's default 50 kHz.
- Touch needs no swap or mirror settings: taps in the four Tile areas hit Tiles 1 to 4 in the right places, and top-edge taps read y of about 20 to 65.
- PSRAM: 8 MB detected. Free internal heap at boot with the bring-up UI: about 147 KB.
- Wi-Fi connected in about 5 s at around -50 dBm.
- Minor: LVGL logged one 67 ms operation at start-up (limit 50 ms).
- **Rounded corners clip content.** Seen on the device: the first character at the top left and the % sign at the top right of the Status bar were cut off (about 12 px from the edge was not enough). Treat the corner regions as unusable: keep Status bar text inset (currently 44 px, to tune), and check that the bottom Tiles and the Dashboard bar are not clipped at the bottom corners. The Tile grid starts 8 px from the sides, so the Tile corners nearest the screen corners need checking too.

## Status bar and Safe area (ticket 03)

Status bar layout: Room left at `safe_inset` (44 px), time centred, then the temperature, a weather icon, then Wi-Fi strength, right-aligned. Weather icons are Material Design Icons glyphs (font `mdi_weather`, downloaded at build time) chosen from Home Assistant's weather condition.

**Verified on the device (2026-11-30):** `safe_inset` 44 px keeps the Status bar clear of both top corners; the bottom Tiles are not clipped at the bottom corners; touch registers along the very bottom edge, with a highest touch y of 479 (the last row of the 480 px screen), so the earlier y=381 ceiling was just where taps had landed. The Status bar order (time, temperature, weather icon, Wi-Fi) was checked on the device.

## Audio

- Vendor examples run 16 kHz, 16-bit, MCLK 256x (4.096 MHz), standard I2S (not TDM), one shared I2S bus for both codecs.
- ES8311 plays back; ES7210 captures. ES7210 mic-to-channel mapping: settled, `left` (ticket 13, below).
- ESPHome `voice_assistant` and `micro_wake_word` need a 16 kHz mono mic, which matches the vendor rate.

### Audio bring-up (ticket 21, firmware 0.11.2)

Configured in `firmware/esp_touch_panel.yaml`: one `i2s_audio` bus (MCLK 42, BCLK 9, LRCK 45) at 16 kHz, 16-bit, `full_duplex: true`; `audio_dac: es8311`; `audio_adc: es7210`; an `i2s_audio` speaker (DOUT GPIO8, mono) and, only to make the bus full duplex, an `i2s_audio` microphone (DIN GPIO10, 16-bit, not started by anything yet). The amplifier (PA_CTRL GPIO46) is a `switch: gpio` held off at boot and switched on only around the `play_chime` script (after the speaker has started, 30 ms before the sound, off 50 ms after the speaker has drained). The Home Assistant button `Play chime` runs it.

What the config check (`esphome config`, ESPHome 2026.11.1) established, for tickets 13 to 15:

- `full_duplex` needs exactly one i2s microphone and the speaker to share sample rate, bits per sample, mode, APLL and MCLK multiple. The microphone's default is 32-bit, so it is set to 16-bit to match the speaker. Any extra microphone or a different rate on the bus is rejected at config time.
- GPIO45 (LRCK) and GPIO46 (PA_CTRL) are strapping pins: ESPHome warns, and the board works with them as I/O in the vendor code. Watch for a boot problem if anything pulls them at reset.
- The ES7210 channel map and `full_duplex` behaviour at run time were left to ticket 13, which settled them (`left` works, below).

Measured on the device (firmware 0.11.2, 2026-12-04; about 147 KB was free before audio):

| | free internal heap | "min_free_ever" |
|---|---|---|
| Audio configured, speaker idle (chime "before") | 93,132 B | 7,667,240 B |
| After the chime, speaker stopped | 93,120 B | 7,667,240 B |

- Configuring audio (bus, ES8311, ES7210, the idle microphone and speaker) costs about **54 KB of internal heap** (147 KB to 93 KB). Playing the chime costs about 12 bytes once it has finished: no leak seen over one chime.
- While playing, the speaker task and a 16,000 byte ring buffer exist (`Created ring buffer with size 16000`); the heap during playback was not logged. Ticket 22 (Sendspin, bigger buffers) will need that figure.
- Sendspin music (ticket 22, firmware 0.12.x, from the device log): free internal heap is about **58 KB while music plays** (84 KB at boot with Sendspin configured, 59 KB with the Panel idle after boot), and about **48 KB while the chime plays over music** (the chime's 450 ms buffer costs about 14 KB while it plays). No leak seen over repeated chimes and tracks. That is a safe margin on this build, but little room for the voice pipeline (tickets 13 to 15): measure again when it is added.
- `min_free_ever` here is `esp_get_minimum_free_heap_size()`, which counts PSRAM too (7.6 MB), so it says nothing about internal RAM. Read the internal low-water mark from `heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL)` if it is needed.
- The chime ran for about 0.57 s (Starting 14:08:18.571, Stopped 14:08:19.138). One main-loop stall of 63 ms (limit 50 ms) was logged just after the start; the `start()` is the likely cause, to watch.

### Voice on demand (ticket 13, firmware 0.18.0, 0.18.1)

Device log (0.18.0, 2026-12-08, no music): free internal heap about 44 KB idle, 35 KB while the speaker plays a reply, lowest seen 29 KB while thinking (ESPHome's microphone ring buffer is 16 KB, the reply's 3 KB). The speaker took about 300 ms to start when the reply arrived and `Cannot receive audio, buffer is full` dropped its first audio; 0.18.1 starts it as the request is heard.

Configured in `firmware/esp_touch_panel.yaml` (checked on the device: see the measurements below):

- `voice_assistant` uses the shared microphone (`mic`, 16 kHz, 16-bit) and a new mixer source `voice_in` for the spoken reply. The pipeline (Whisper, Piper, built-in intents) is chosen on the Panel's device in Home Assistant. It starts from a tap on the Status bar, a gap between Tiles or the bottom strip, or the user key (on an awake Panel; on a sleeping one the key only wakes it).
- The amplifier switches on when the reply starts and off after it (unless music or the chime still play). Music is ducked from the moment voice starts until the request ends.
- **Microphone channel mapping: settled.** The substitution `mic_channel` (`left` by default) picks the ES7210 channel the microphone reads. If the Panel never hears speech (the Listening screen reaches Thinking only after silence, or Home Assistant's Assist log shows empty speech), flip it to `right`, reflash and try again; record the working value here: **Verified on the device (firmware 0.18.3, 2026-12-08): `left` works**, speech was recognised correctly every time..
- **Memory headroom, measured (firmware 0.18.3, 2026-12-08, one-tile Dashboard, no music, USB power):** Each Listening screen stage logs `voice: stage=N muted=M free_internal=B`; record the lowest figure seen with the screen, Wi-Fi and a voice request running here, and compare with the 58 KB seen while music plays (ticket 22): free internal heap is about **64 KB idle, 58 KB while listening and thinking, 54.5 KB while the reply plays** (the lowest sampled, logged at the stage events, so the true low-water mark may be a little lower), back to 64 KB after each request over six requests: no leak. Voice together with music playing, and a busier Dashboard (the 0.18.0 log with three Tiles and the media view showed 35 KB while a reply played), are not measured..
- **Wake word (ticket 14, firmware 0.19.0, verified on the device, see its checklist in `docs/testing.md`):** `micro_wake_word` shares the microphone `mic` with the voice assistant. It listens only while USB power is connected, the mic is not muted and no request is on screen (`voice_apply` starts and stops it; it also stops itself after a detection). Four stock models are compiled in (`okay_nabu`, `hey_jarvis`, `hey_mycroft`, `alexa`; the repository's `v2` list), one enabled at a time by the `Wake word` select. Models and their tensor arenas live in PSRAM (`prefer_internal_ram` is off). Its memory is covered by the 30 minute run in the Room beacon note below (lowest free internal heap 39.8 KB, no downward trend).
- **Wake word over music (device log, 2026-12-09, firmware 0.19.0):** with music at about 77% volume the wake word was not heard, with the detector running and its ring buffer clean; at low volume it worked. The speaker sits beside the microphones and there is no echo cancellation, so over loud music use a tap or the key. The ring buffer overflowed only at music start/stop and Home Assistant pushes (main loop stalls of up to 1.1 s), which resets detection briefly. Free internal heap stayed at or above about 36 KB through wake word, music and voice.
- **Room beacon (ticket 12; measured 2026-12-11 on firmware 0.23.6 over Wi-Fi, on battery, idle):** the beacon runs and Bluetooth tasks are up (`hciT`, `BTU_TASK`, `BTC_TASK`, `btController`). Free internal heap 99.5 KB at 20 s and 99.5 KB at 60 s (lowest 92 KB), no crash, boot marked successful. It only fits because the LVGL draw buffer moved to PSRAM (`buffer_size: 50%`; the 25% buffer took 115 KB of internal RAM, found with the heap report). **30 minute run (33 min, USB power, one voice request, 0.23.6):** no restart; free internal 87 to 99 KB at each 5 minute report, lowest ever 39.8 KB (during use), PSRAM about 6.0 MB free, no downward trend; wake word and voice worked with Bluetooth on. Original note (0.23.0, before the finding): `esp32_ble_beacon` advertises an iBeacon (UUID in `beacon_uuid`) so Bermuda can place the Panel (ADR 0002, `docs/rooms.md`). Bluetooth, the screen, Wi-Fi and voice now share the internal heap.
- The Listening screen is drawn in LVGL's top layer, so the Screenshot (active page only) does not show it.
- **Checked on the device (0.18.5, 2026-12-08, owner report and log):** 13 voice requests with the Screenshot entity open (71 pictures) and music playing: no crash or reboot, no Screenshot taken during a request, internal heap never below about 48 KB (53 to 65 KB at the other stages). Left as is: with music playing, `Cannot receive audio, buffer is full` appeared on 2 of 13 requests (1 and 4 chunks), about 150 ms after Home Assistant pushed the new state (layout, Tiles, media Detail view; one `lvgl took a long time` warning of 226 ms): that push holds up the main loop as the reply's first audio arrives. Nothing was heard wrong. If clipped replies are reported, pause the redraw as well during replies.
- **Crash found (0.18.3, 2026-12-08):** with the Screenshot entity open (a picture every 2 s) and many voice requests on battery, the Panel aborted with `std::bad_alloc` in `PanelScreenshot::capture_()`. Free internal heap was about 35 to 47 KB and fragmented while voice ran. The old guard checked the largest free block of any memory (`MALLOC_CAP_8BIT`, which counts PSRAM), so it always passed, and the 17.5 KB JPEG copy was then made in the internal heap. 0.18.4 keeps the copy in PSRAM and serves the last picture if it cannot be allocated.

## AXP2101 (battery)

- No vendor example enables any rail; display and audio work on power-on defaults (confirmed on the device, below).
- Registers (from XPowersLib): battery percent `0xA4` (-1 when no battery), charging state `STATUS2 0x01` bits 7:5 (1 charging, 2 discharging, 0 standby), battery voltage ADC `0x34/0x35` with the ADC enabled in `0x30` bit 0. Battery presence is `STATUS1 0x00` bit 3.
- Not in core ESPHome, so the battery readout is a custom component (see CLAUDE.md decisions). Percentage can misreport on Waveshare AMOLED boards, so keep a voltage-curve fallback.

### Battery readout (ticket 05)

- Component: `firmware/components/axp2101_battery/`. The conversion (`battery.h`) is a pure function with C++ unit tests (`tests/firmware`). It uses the chip's percentage unless it is missing or, while discharging, differs from the voltage curve by more than 25 points; while charging the voltage is inflated, so only an invalid chip value is replaced. "USB power" (the bolt) is `STATUS1` bit 5 (VBUS good); "charging" is `STATUS2` bits 7:5 = 1.
- The component only enables the battery voltage ADC (`0x30` bit 0). It touches no power rails.
- **Rail setup: not needed (checked on the device, 2026-11-30).** With no rail setup the chip answered and gave sane readings: battery present, discharging (`status1=0x18 status2=0x55`), 3.74 to 3.75 V with the chip reporting 54%, which agrees with the voltage curve (about 43%) within the 25 point limit. The component logs the raw registers every 10 s (`raw status1=... chip_pct=... vbat=...`). 
- Exposed to Home Assistant by the native API on the Panel's ESPHome device: `Battery` (percentage), `Battery voltage`, `Battery charging`, `USB power`.

## Screen power (ticket 11, firmware 0.17.0)

- Dim and sleep come from time since the last touch (`firmware/components/panel_power/power_logic.h`, unit tested): dim at 30 s, asleep at 2 minutes. Both only change the display's brightness (command 0x51 through ESPHome's `mipi_spi` light): dim is a quarter of the owner's setting, asleep is 0. On an AMOLED a black or brightness-0 screen draws next to nothing, but the CPU, LVGL and Wi-Fi keep running (light power-save, ADR 0003), so the saving is the display's share only. Measured on the device (2026-12-07): no noticeable difference in battery between asleep and in use, so the saving is negligible on this small battery; accepted.
- LVGL keeps running while asleep, so the Screenshot (ticket 20) shows the awake view whenever it is asked for.
- Wake: touch (a shield over the screen takes the waking touch so it does not press a Tile), the user key GPIO18 (wiki only: polarity unverified, so either edge wakes), and pickup.
- Pickup uses the QMI8658 through ESPHome's `motion` platform (`moving` binary sensor, 0.2 g for 300 ms since 0.17.3 (0.1 g for 200 ms woke a Panel sitting on a window sill), sampled every 100 ms with the accelerometer at 62.5 Hz). **Verified on the device (2026-12-07):** the sensor works and picking the Panel up wakes it. It is a little too sensitive: a Panel sitting on a window sill woke by itself without being touched (vibration or a bump is the likely cause). Firmware 0.17.3 raised the threshold to 0.2 g and the duration to 300 ms; checked on the device (2026-12-07): a heavy tap next to the Panel no longer wakes it, and picking it up still does. If it still wakes by itself, raise them again, or turn `Wake on pickup` off. The Home Assistant switch `Wake on pickup` turns it off. If it proves unusable, record why here.

## ESPHome support for the open questions

| Question | Answer |
|---|---|
| QMI8658 motion sensor | Yes: `motion` platform, address 0x6B. Introducing version unverified, assume 2026.10 or earlier. Lift-to-wake is therefore feasible. |
| Voice timers | Yes: `on_timer_started/updated/finished/cancelled` on `voice_assistant`. Timers arrived around 2024.6.0. |
| Browser USB flashing | Yes, via Web Serial when the dashboard is served over HTTPS or localhost; plain HTTP redirects to web.esphome.io. Introducing version unverified. |

## Acceptance run (60 minutes, everything on, 2026-12-21)

USB power, Wi-Fi, Bluetooth proxy, wake word, music, voice by wake word, timers, chime and the Screenshot view all in use. Results from the device log:

- **No restart, no crash marker:** uptime ran continuously from 15:13 to 16:15; no panic, abort or disconnect lines.
- **Internal heap:** free is flat at about 86.6 KB at the 5 minute reports (86,632 bytes at 16:13, 86,652 at 15:58): no downward trend. Lowest free at a report: 77,100 bytes (music playing). **Lowest `min_free` in the run: 32,924 bytes** (it stepped down 70,312, 42,328, 36,068, 32,924 with music, the chime and voice replies, then held for the last 35 minutes).
- **PSRAM:** free about 6.02 MB at the end (6,018,224 bytes); lowest `min_free` 5,193,200 bytes.
- **Chime:** costs about 9 KB of internal free while it plays (79 KB to 69.8 KB).
- **Seen, not failures:** `panel_screenshot` took 400 to 1000 ms per capture with the Screenshot view open (every 2 s), stalling the main loop; when music started the speaker took 347 ms and the wake word's ring buffer was reset twice. `Cannot receive audio, buffer is full` twice on a spoken reply; both replies were heard in full. The `min_free_ever` value in the `music:`, `chime:` and `set_layout` log lines is the PSRAM-inclusive figure (about 5.3 million), not internal RAM.

## Original unverified list

The first spec listed these as unverified. Outcome of each:

- **Wi-Fi power saving against battery:** `light` kept (ADR 0003); taps stayed quick on battery. The battery current difference between modes was never measured. Decision at the acceptance pass (2026-12-21): leave it at `light`; v1 does not measure it.
- **Internal RAM cost of large pushes:** no failure seen with the largest pushes in use (media view, Tiles, forecast); the lowest internal free heap ever logged is 29 KB (voice, 0.18.0) and 39.8 KB in the 30 minute run. The 60 minute acceptance run (2026-12-21) is recorded under "Acceptance run" below: lowest internal `min_free` 32,924 bytes.
- **Bottom-edge touch:** settled. Touch registers to y=479 (see Status bar and Safe area above).
- **Bluetooth, LVGL, voice and wake word together in RAM:** settled for 33 minutes by ticket 12 (no restart, no downward trend, lowest 39.8 KB, draw buffer in PSRAM); the 60 minute run with everything on (2026-12-21) ran with no restart and no downward heap trend, see "Acceptance run" below.
- **Microphone channel:** settled, `left` (ticket 13). Microphone gain was left at its default and speech is recognised, including over music at low volume. Voice over music with the busier Dashboard is covered by the acceptance pass.
- **Battery chip rail setup:** settled, not needed (see AXP2101).
- **Pins read only from the wiki:** GPIO18 (user key) is proved by use: it wakes the Panel and starts voice. GPIO41 (SD CS), 17 and 21 (IMU interrupts) and 13 (RTC interrupt) are not used by the firmware, so they stay flagged "wiki only" and are not needed for v1.
