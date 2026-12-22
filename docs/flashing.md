# Building and flashing the Panel

Firmware: `firmware/esp_touch_panel.yaml` plus the local components in `firmware/components/`. It needs ESPHome 2026.10 or newer (checked on 2026.11.1) and internet access on the first build (it downloads the weather and Tile icon fonts and the repository itself). The version is `fw_version` at the top of the file (`docs/versioning.md`).

## What to install

You do not copy the firmware files. Your config is a short stub that pulls the firmware and its components from this repository, pinned to a release so the firmware matches the integration of the same release:

- Copy [`firmware/example/esp-touch-panel.yaml`](../firmware/example/esp-touch-panel.yaml) to your ESPHome configuration folder (on the Home Assistant add-on, `/config/esphome/`) (if you forked the repository, change the owner in the stub's GitHub addresses to your own). The repository must be public: ESPHome fetches it without a login. Leave `@1.0.0` and `ref: 1.0.0` as they are (they must be the same release).
- The integration is separate: install it with HACS (see the README), not by copying files.

Keep `name: esp-touch-panel` as it is (do not set another `name` in the stub): the events the Panel sends to Home Assistant are named after it, and the integration listens for those.

To move to a new release later, change both the `@` and the `ref:` to the new release and install again.

**Working on the firmware yourself:** in the stub, replace the `packages:` line with a local include of your clone's `firmware/esp_touch_panel.yaml` and the `external_components:` source with `type: local` and the path of your clone's `firmware/components`.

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
2. Copy the stub from "What to install" into the add-on's configuration folder and open it.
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
