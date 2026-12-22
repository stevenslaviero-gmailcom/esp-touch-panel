# ESP Touch Panel

A battery-powered touch and voice device for Home Assistant, built on the **Waveshare ESP32-S3-Touch-AMOLED-2.16**. Its screen shows dashboards of controllable tiles, it switches dashboards as it moves between rooms, and you can talk to it through Home Assistant's Assist.

> **Unsupported, fork it.** Most of this project was written with Claude (Anthropic's AI coding assistant). The author does not maintain it and has no time to answer questions. The Issues tab exists only because HACS expects one, and only collaborators can open issues there, so please don't expect any reply: **nobody reads or answers pull requests either**. It is offered **as it was at the time of publishing**: if you want changes, fork it.

## What it is

Two parts that are released together:

- **The firmware** (`firmware/`, ESPHome): the screen, touch, status bar, tiles, detail views, timers, wake word and voice, screen sleep and battery.
- **The integration** (`custom_components/esp_touch_panel/`, Home Assistant): owns what the Panel shows, pushes it to the Panel and turns taps into service calls. It also adds the **Touch Panel Editor**, a sidebar page where you build dashboards, and installs the custom sentences the voice features need.

Tiles cover switches and lights, sensors, scenes, weather, climate, media players (with album art), to-do lists and timers. Room detection uses an iBeacon the Panel broadcasts and [Bermuda](https://github.com/agittins/bermuda), with Bluetooth proxies in each room. The words used throughout are in [GLOSSARY.md](GLOSSARY.md); the decisions and why are in [docs/adr/](docs/adr/).

## You need

- A Waveshare ESP32-S3-Touch-AMOLED-2.16 (the pins and drivers are for this board only).
- Home Assistant with [HACS](https://hacs.xyz/) (or the Marketplace), and the ESPHome Device Builder add-on, ESPHome 2026.10 or newer.
- Optional: Bermuda and a spare ESP32 per extra room, for Room detection ([docs/rooms.md](docs/rooms.md)).
- An Assist pipeline with a speech-to-text and text-to-speech service, for voice.

## Install

Use the **same release** for both parts (the examples say `1.0.0`).

1. **The integration.** In Home Assistant, HACS (or the Marketplace): **Add from a GitHub link** or **Custom repositories**, paste `https://github.com/stevenslaviero-gmailcom/esp-touch-panel`, category **Integration**. Install it, then restart Home Assistant.
2. **The firmware.** Copy [`firmware/example/esp-touch-panel.yaml`](firmware/example/esp-touch-panel.yaml) to your ESPHome configuration folder (if you forked this repository, change the owner in its GitHub addresses to your own), add the secrets ([`firmware/secrets.example.yaml`](firmware/secrets.example.yaml)) to the ESPHome Secrets editor, and install it to the Panel by USB. The stub pulls the firmware and its components from this repository at the release you named. Details: [docs/flashing.md](docs/flashing.md).
3. **Add the Panel.** In Home Assistant, add the Panel's ESPHome device (it asks for the encryption key), then add the **ESP Touch Panel** integration and open the **Touch Panel Editor** from the sidebar.

The integration copies its voice sentence files into `/config/custom_sentences/en/` by itself ([docs/timers.md](docs/timers.md), [docs/voice-list.md](docs/voice-list.md)).

## More

[docs/README.md](docs/README.md) lists everything: hardware notes, rooms, timers, the Voice list, Tile options, the on-device test checklists, [versioning and releasing](docs/versioning.md) and [what v1 does not do](docs/known-gaps.md).

## Licence

[MIT](LICENSE).
