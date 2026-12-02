# The Screenshot uses ESPHome's native camera interface

The Panel exposes its **Screenshot** as a camera entity by implementing ESPHome's `camera::Camera` interface in a small local component (`firmware/components/panel_screenshot/`). Home Assistant's ESPHome integration then creates the camera entity itself and asks the Panel for a picture whenever the entity is opened. The integration in `custom_components/` is not involved.

The spike's question was whether this works without a real camera. By reading ESPHome 2026.11.1, it should: `camera::Camera` is an abstract interface (a listener list, an image reader, `request_image`), `esp32_camera` is only one implementation, and the API server only needs `Camera::instance()`. The firmware renders the active LVGL screen with `lv_snapshot_take` (needs `-DLV_USE_SNAPSHOT=1`), as RGB888 (B, G, R in memory, the encoder's BGR888), and encodes it with ESPHome's `camera_encoder` (software JPEG, quality 80). The picture goes out in chunks, so the API's 32 KB message limit does not apply.

## Considered Options

- **Firmware POSTs the picture to a webhook in the integration, which exposes the camera entity.** Works for certain, but adds an endpoint, an auth question and integration code, and the entity would not be on the ESPHome device. Kept as the fallback if the native path fails on the device.

## Consequences

- Not compiled or run when this was written (no toolchain access): the config validates, the C++ is unbuilt. Verify on the device; if the native path fails, switch to the webhook.
- A request is served on the next main loop pass, so it never races LVGL. Encoding blocks the loop for the duration (logged as `Screenshot taken in N ms`).
- LVGL's top and system layers are not part of a screen snapshot. Nothing in the firmware draws there today.
- The integration is unchanged, so only the firmware version moves (0.9.0).
