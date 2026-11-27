# Testing without the work computer

The work computer blocks some USB devices, so the Panel never needs to touch it. Flash and test from a personal computer, and bring back only log text.

## Who does what

| Step | Where |
|---|---|
| Edit firmware, validate config (`esphome config`) | Work computer (this repo) |
| Compile and first USB flash | Personal computer or Home Assistant's ESPHome Device Builder (Chrome or Edge) |
| Later updates | Over Wi-Fi from the Device Builder (no USB) |
| Read logs | Device Builder "Logs" view, over Wi-Fi |

A compile on the work computer is not needed. The Device Builder add-on compiles on the Home Assistant server.

## Round trip

1. I update `firmware/esp_touch_panel.yaml` and tell you what to test.
2. On the personal computer, paste the YAML into the Device Builder, add your secrets there (never in this repo), and install. Only the first install needs USB.
3. Run the checklist for that milestone (below) while the Device Builder **Logs** view is open. Logs run at DEBUG level and include a 60-second diagnostics report.
4. Copy the log into a text file and bring it back. Check it first and remove anything you consider sensitive. A log can contain your Wi-Fi name and the device's IP address. It should not contain passwords or the API key, but check.
5. Save it in `docs/test-logs/YYYY-MM-DD-<milestone>.log`, or paste the relevant lines into the chat. Add one or two sentences on what you saw on screen, and a photo description if the screen looked wrong.

Whether moving logs between computers is allowed is your employer's policy to apply. Plain log text is the smallest thing to carry. If even that isn't permitted, describe what you see and I'll work from that.

## Milestone 2 checklist (bring-up)

Capture the log from power-on until you've done all of the following:

- [ ] Let it boot for about a minute without touching it.
- [ ] Tap each tile once, in order 1, 2, 3, 4.
- [ ] Tap the four screen corners once each (top-left, top-right, bottom-left, bottom-right).
- [ ] Note on paper: does the screen show the status line and four tiles? Is anything cut off, offset, or showing a coloured edge line? Are the tiles where the log says you touched?

## What the log will answer

| Log line | Answers |
|---|---|
| I2C scan results | Which devices respond and at which addresses, including the touch chip's real address |
| `touch x=… y=…` | Whether touch is mirrored or swapped (corner taps should read near 0/0, 480/0, 0/480, 480/480) |
| `Tile N tapped` | Whether touches land on the right tiles |
| Debug report | Reset reason, free heap, PSRAM size, so memory headroom is known before adding voice |
| Boot errors | Display or touch init failures |
