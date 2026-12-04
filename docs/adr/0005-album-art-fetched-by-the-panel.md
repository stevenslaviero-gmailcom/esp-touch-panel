# The Panel fetches album art itself, from the URL the integration pushes

The media player **Detail view** shows the **Album art** of what is playing. The integration pushes the artwork's URL in `set_detail` (field `art`); the firmware downloads and decodes it with ESPHome's `online_image` (via `http_request`), scaled down to fit 168 by 168 pixels, and draws it in the middle of the media player view.

The URL comes from the entity's `entity_picture_local` (Home Assistant's media proxy path, which carries its own access token) or else `entity_picture`. A path is made absolute with the **internal** URL (Settings, System, Network), so that has to be set and reachable from the Panel; an absolute URL is pushed as it is.

## Considered Options

- **The integration downloads the picture, shrinks it and serves a small image from its own endpoint.** Kinder to the Panel (a small baseline JPEG every time, whatever the source) but adds an HTTP view, an auth token of our own and an image library dependency. Kept as the fallback if the Panel cannot decode what the sources send.
- **Push the picture's pixels through the ESPHome action.** Not possible: an action call is far too small for an image.

## Consequences

- Not compiled or run on the device when this was written; verify there. Known risks: progressive JPEGs or very large pictures may fail to decode or run out of memory (the Panel logs `Album art download failed` and shows the note symbol), and an `https` internal URL costs the Panel memory for TLS (certificates are not verified, and `verify_ssl: false` applies to every `http_request` the firmware makes, not only album art).
- A blurred full-view background (a second, tiny download stretched over the view) was tried in firmware 0.13.0 and dropped in 0.13.4: LVGL here cannot scale RGB565 images (`Color format 0x12 is not enabled`, a flood of warnings) and the Panel crashed on the device. Not to be retried without a different approach.
- The firmware keeps the last URL, so each picture is downloaded once; a failed download is retried on the next push.
- `set_detail` gained a variable, so the integration and firmware must be updated together.
