# 39: Documentation sweep for v1

**What to build:** The hardware notes, the flashing guide and the docs entry point match what is true today. Wording that says a thing is "not yet run on the device" or "unverified" is removed where it was settled long ago (microphone channel, rail setup, wake word, Bluetooth beside LVGL and voice in RAM, bottom-edge touch as far as already recorded). The flashing guide describes the current firmware: the components to copy, the secrets (including the encryption key secret), and first-boot checks that match today's screen. A short index lists the other documents. Each item in the original spec's list of unverified items gets a one-line outcome in the hardware notes, or is marked "to be settled by the acceptance pass" where it needs the device. See `.scratch/v1-acceptance/spec.md`.

**Blocked by:** None (can start immediately).

**Status:** done

- [x] The hardware notes no longer call settled items unverified or "not yet run on the device"
- [x] The flashing guide matches the current firmware, components and secrets, and its first-boot checks match today's screen
- [x] A short index of the documents exists and links each one
- [x] Each item in the original spec's unverified list has an outcome line, or is marked as left for the acceptance pass
- [x] Wording matches the glossary; no version bump (documents only)

## Comments

2026-12-18: Documents only, no version change. Rewrote `docs/flashing.md`, added `docs/README.md` (index), swept `docs/hardware.md` (settled items no longer unverified; "Original unverified list" gives each item an outcome; Wi-Fi power saving battery drain, large-push RAM and the 60 minute all-on run are left to the acceptance pass, ticket 41).
