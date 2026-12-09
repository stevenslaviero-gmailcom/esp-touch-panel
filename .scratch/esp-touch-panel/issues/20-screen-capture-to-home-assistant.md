# 20: See what the Panel is showing, from Home Assistant

**What to build:** A **Screenshot** of the Panel: a picture of everything its screen is showing right now, viewed from the Panel's device in Home Assistant, so the owner can copy it into a troubleshooting conversation instead of describing layout problems in words (for example, a control clipped at a rounded corner, or a handle in the wrong place).

**Blocked by:** none

**Status:** done

**Found while:** verifying ticket 19 on the device.

## Decisions (settled by grilling)

- **Permanent feature, kept small.** No Tile, nothing on the Panel's own screen.
- **Whole screen as seen.** Includes the Status bar, Dashboard bar, Quick settings, a Detail view, the Listening screen and the timer alert, not just the Dashboard area.
- **How it appears.** A camera entity named "Screenshot" on the Panel's device (state "Idle"). Opening the entity asks the Panel for a fresh picture. No button, no stored history, no service call.
- **Panel asleep.** The Panel takes a Screenshot of the awake view, then returns to its previous sleep state.
- **Every request is fresh**, including a thumbnail refresh when the device page loads. If battery cost turns out to matter, revisit as its own ticket.
- **Timeout or failure.** If no picture arrives within about 5 seconds, or a buffer cannot be allocated, the entity serves the last Screenshot it has. A failure is logged and never affects the Panel.
- **Format.** JPEG, around quality 80.
- **Transport.** Spike first: the firmware implements ESPHome's native camera interface so Home Assistant's ESPHome integration creates the entity itself. If that does not work without a real camera, fall back to the firmware POSTing to a webhook in the `esp_touch_panel` integration, which exposes the camera entity. Offer an ADR once the transport is chosen.

## Research findings (2026-12-02, unverified on device)

- ESPHome bundles LVGL 9.6.0 with `LV_USE_SNAPSHOT` off. `-DLV_USE_SNAPSHOT=1` in `esphome: build_flags` should enable it and `lv_snapshot_take` can be called from a lambda. Not yet built.
- A snapshot covers one object and its children. Content on LVGL's top or system layers is not included unless snapshotted and composited separately. The firmware has no obvious top-layer use, so this may not matter.
- 480x480 costs about 450 KiB as RGB565. Whether LVGL's allocator puts it in PSRAM is unchecked.
- ESPHome's native camera path streams JPEG in small chunks, so the 32 KB message limit does not apply. ESPHome has a `camera_encoder` that encodes RGB565 to JPEG. Whether a `camera::Camera` subclass works without `esp32_camera` is **unknown**; this is the spike's question.
- A custom integration can expose the fallback as a `camera` entity and receive the picture through a webhook handler that reads the raw request body.

## Acceptance

- Opening "Screenshot" in Home Assistant shows the current screen, on the Panel awake and asleep.
- A side-by-side with the physical screen matches for: the Dashboard with Status bar and Dashboard bar, the Quick settings strip, a Detail view and the timer alert. Layer compositing is added only if a difference appears.
- A slow request or failed allocation serves the last Screenshot, logs it, and leaves the Panel unaffected.
- Firmware and integration each get a MINOR bump, with the floors in `tests/test_versions.py` raised in the same commit (`docs/versioning.md`). Behaviour that can be tested without hardware has tests in `tests/`.
- Verified on the device.

## Comments

- 2026-12-02: Spike settled on paper, built but **not compiled** (no toolchain download here; `esphome config` passes). The native camera interface needs no real camera: see ADR 0004 and `firmware/components/panel_screenshot/`. Firmware 0.9.0. The integration needs no change, so it keeps 0.9.1 (the acceptance line asking for an integration MINOR bump applies only to the webhook fallback). The Panel has no sleep state yet (ticket 11 not built), so "asleep" is not handled. Still to do on the device: compile, open "Screenshot", check colours (BGR order), timing in the log (`Screenshot taken in N ms`), the side-by-side, and a failed allocation. If the native path fails, fall back to the webhook.
- 2026-12-02: On the device (firmware 0.9.0): the entity appears and the capture logs `Screenshot taken in 339 ms`. The apparent one-minute wait was the entity's more-info view not requesting a picture; the download snapshot button gets one fast. Firmware 0.9.1 adds request and sent timing logs. Still to check: colours, side-by-side, failure fallback.
- 2026-12-02: Decision: the entity's open view is not reliable through Home Assistant here (it needs the component folder in `/config/esphome/components/` kept in step with the YAML, and was never confirmed working), so the **download snapshot button** is the way to get a Screenshot. Firmware 0.9.3 keeps the stream handling, which is harmless. Remaining: the asleep case, moved to ticket 11 (needs the sleep state), and the unticked checklist items in `docs/testing.md`. Ticket 20 stays open until those are done.

## Comments

Closed by the owner after using it on the device (firmware 0.18.5 and later). Transport and memory notes: ADR 0004 and docs/hardware.md.
