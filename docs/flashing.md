# Building and flashing the Panel

Firmware: `firmware/esp_touch_panel.yaml` plus the local components in `firmware/components/`. It needs ESPHome 2026.10 or newer (checked on 2026.11.1) and internet access on the first build (it downloads the weather and Tile icon fonts). The version is `fw_version` at the top of the file (`docs/versioning.md`).

## What to copy

The YAML refers to local components (`external_components`, `path: components`), so they must sit beside it in the ESPHome configuration folder:

- `esp_touch_panel.yaml`
- `components/` with all six folders: `axp2101_battery`, `panel_power`, `panel_screenshot`, `panel_text`, `panel_timers`, `panel_voice`

On the Home Assistant add-on that folder is `/config/esphome/`. The integration is separate: copy `custom_components/esp_touch_panel/` to `/config/custom_components/esp_touch_panel/` and restart Home Assistant (see `docs/testing.md`).

## Secrets

Add these keys to the add-on's **Secrets** editor (or `secrets.yaml`; `firmware/secrets.example.yaml` lists them):

| Key | Used for |
|---|---|
| `wifi_ssid`, `wifi_password` | Wi-Fi |
| `fallback_password` | The Panel's fallback access point |
| `esp_touch_panel__encryption_key` | The Panel's native API encryption key |
| `api_key` | The Bluetooth proxy (`ble_proxy.yaml`) only |

Generate each key with `openssl rand -base64 32`. The Panel and the proxy use different key names, so each device can have its own key.

## With the ESPHome Device Builder (Home Assistant add-on)

1. Add the secrets above.
2. Copy the files from "What to copy" into the add-on's configuration folder and open `esp_touch_panel.yaml`.
3. Plug the Panel into your computer with USB-C. If it isn't detected, hold **BOOT** while plugging in.
4. Choose **Install → Plug into this computer** (Chrome or Edge; the dashboard must be served over HTTPS or localhost for browser USB flashing, otherwise it redirects to web.esphome.io).
5. After the first flash, updates go over Wi-Fi.
6. In Home Assistant, add the Panel's ESPHome device (it asks for the encryption key) and the **ESP Touch Panel** integration, then open the **Touch Panel Editor** from the sidebar to set up Dashboards.

The second Bluetooth proxy (`ble_proxy.yaml`) is flashed the same way: see `docs/rooms.md`.

## What to check on first boot

- The log's first lines say `ESP Touch Panel firmware X.Y.Z` with the version you flashed.
- The I2C scan lists all six devices: AXP2101 `0x34`, ES8311 `0x18`, ES7210 `0x40`, QMI8658 `0x6B`, PCF85063 `0x51` and the touch chip `0x5A`.
- Before the integration connects the Panel shows its offline look; once it connects, the screen shows the **Status bar** (Room, time, temperature and weather icon, Wi-Fi, battery with a bolt when on USB power) and the **Dashboard** with its Tiles, the Dashboard bar dots below them and the pin icon at the bottom right.
- Nothing is clipped at the rounded corners (the **Safe area** is `safe_inset`, 44 px) and a tap on a Tile does what it says; taps need no swap or mirror settings.
- If the screen stays black or has a green edge line, see the display notes in `docs/hardware.md`.
- Free internal heap at boot is logged by the `heap:` lines; the figures to compare with are in `docs/hardware.md`.
