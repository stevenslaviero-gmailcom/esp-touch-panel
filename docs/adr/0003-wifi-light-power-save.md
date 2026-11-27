# The Panel keeps Wi-Fi in light power-save mode

The firmware sets `wifi: power_save_mode: light` explicitly (ESPHome's default for ESP32). The push-link prototype saw a Tile round trip of about 10 ms with traffic flowing and 50 to 90 ms after idle gaps; that extra wait is the radio waking at the next access point beacon.

## Considered Options

- **`none` (radio always awake)**: removes the idle-gap latency, but costs battery continuously on a device whose purpose is to be carried around on battery. The gain is 50 to 90 ms on the first action after an idle period.
- **`high`**: longest sleeps and the most latency. Not worth the risk of missed pushes and slow taps.

## Consequences

- A tap after an idle period reaches Home Assistant tens of milliseconds later than during continuous use, which is below what a person notices for a Tile tap.
- Battery life is the priority in the spec, so the saving is kept. Revisit if the on-device checklist for ticket 02 shows taps or pushes feeling slow, or once the battery indicator (ticket 05) lets the difference be measured. Voice streaming (later tickets) may need `none` while a conversation is active.
- Checked on the device (2026-11-27, ticket 02): after a minute idle on battery, taps still updated the Tile quickly, so `light` was kept. The battery current difference between modes was not measured.
