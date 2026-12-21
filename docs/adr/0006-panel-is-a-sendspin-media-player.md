# The Panel is a Sendspin media player, at the voice sample rate

The Panel plays music from Music Assistant out of its own speaker by being a Sendspin player (ESPHome `sendspin`, `media_source`, `speaker_source`) rather than only a controller of other players. The shared I2S bus runs at the one rate voice needs (16 kHz) in `full_duplex` mode, because the owner said music quality is not important.

## Considered Options

- **Plain Home Assistant `play_media` URLs through ESPHome's speaker media player.** More stable, but Music Assistant would not stream to it as a first-class player, and there is no title or artwork. Not chosen; possible later if Sendspin proves too unstable.
- **48 kHz stereo for music quality.** Conflicts with the 16 kHz voice pipeline on one bus (research file, section on the shared bus). Not chosen.

## Consequences

- Sendspin is experimental in ESPHome 2026.11.1 and needs a Music Assistant with Sendspin support (2.10.15 stable worked; the research file said 2.11.0b4); the audio bring-up and Sendspin checklists verify it on the device.
- Home Assistant's own card for the Panel's player shows state and volume only. Title and Album art appear on the Panel.
- Heap is tight (about 147 KB internal free before audio); `docs/hardware.md` records it.
