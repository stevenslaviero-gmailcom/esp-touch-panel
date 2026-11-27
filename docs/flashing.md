# Building and flashing the Panel

Firmware (bring-up plus the ticket 01 Tile renderer; see the ticket 01 checklist in `docs/testing.md` once the integration is installed): `firmware/esp_touch_panel.yaml`. It validates against ESPHome 2026.11.1 but has **not yet been compiled or run on the device**.

## With the ESPHome Device Builder (Home Assistant add-on)

1. In the add-on's **Secrets** editor, add the keys from `firmware/secrets.example.yaml` (`wifi_ssid`, `wifi_password`, `fallback_password`, `api_key`). Generate the key with `openssl rand -base64 32`.
2. Create a new device, then paste in the contents of `firmware/esp_touch_panel.yaml`.
3. Plug the Panel into your computer with USB-C. If it isn't detected, hold **BOOT** while plugging in.
4. Choose **Install → Plug into this computer** (Chrome or Edge; the dashboard must be served over HTTPS or localhost for browser USB flashing, otherwise it redirects to web.esphome.io).
5. After the first flash, updates go over Wi-Fi.

## What to check on first boot

- Screen shows a black background, a status line (Home / --:-- / 100%) and four tiles. Once the integration connects, Tile 1 shows the light's name and state instead of its placeholder text.
- Tapping a tile logs `Tile N tapped` in the device logs. If taps land in the wrong place or are mirrored, touch orientation needs adjusting (vendor sources disagree on the mirror settings).
- The I2C scan in the log lists the touch controller address. Expect AXP2101 `0x34`, ES8311 `0x18`, ES7210 `0x40`, QMI8658 `0x6B`, PCF85063 `0x51` and the touch chip (believed `0x5A`).
- If the screen stays black or has a green edge line, see the offset and buffer notes in `docs/hardware.md`.
