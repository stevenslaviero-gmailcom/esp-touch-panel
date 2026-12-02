# 20: See what the Panel is showing, from Home Assistant

**What to build:** A way to capture what the Panel's screen is showing right now and view it in Home Assistant, so the owner can copy it into a troubleshooting conversation instead of describing layout problems in words (for example, a control clipped at a rounded corner, or a handle in the wrong place).

**Blocked by:** none

**Status:** needs-triage

**Idea, not yet a design.** Nothing here is decided. ESPHome has no built-in screenshot, and none of the approaches below has been checked.

**Questions to settle (grill, or research first):**
- How is the picture taken? LVGL can snapshot its drawing into a buffer; check it is available in the ESPHome build and what a 480x480 frame costs in memory on this device.
- How does it reach Home Assistant? A picture entity from the firmware, an HTTP endpoint on the device, or something else.
- When is it taken? On demand only (a button in Home Assistant), so it costs nothing the rest of the time.
- Does the capture include the Status bar and everything drawn over the screen, as the owner sees it?
- Which format is small enough to send and easy to copy out of Home Assistant?

**Why now:** Found while verifying ticket 19 on the device: layout problems are slow to explain by description alone.

- [ ] To be written once the questions above are settled
