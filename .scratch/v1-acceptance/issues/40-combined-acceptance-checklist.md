# 40: Combined acceptance checklist

**What to build:** One "v1 acceptance" section in the testing document that the owner runs once on the finished Panel from the personal computer. It names the firmware and integration versions to install and is organised by area: Safe area at all four corners, touch including the bottom edge, battery charging and discharging, offline and reconnect (Home Assistant stopped and restarted, Panel reboot), Room switching, Pinned and the Home fallback, voice by tap, key and wake word, wake word only while charging, timers, the list, screen power and Quick settings, music with ducking, the Screenshot during voice, and the Touch Panel Editor (a Tile's Nickname, icon and colour, Dashboard add, reorder and remove, and the settings for the whole home, each seen on the Panel without a reflash). It also gives the 60-minute run recipe and its pass criteria. Per-ticket checklists stay as history. See `.scratch/v1-acceptance/spec.md`.

**Blocked by:** None (can start immediately).

**Status:** done

- [x] The section names the firmware and integration versions to install
- [x] Every area listed above has tick boxes written in the style of the existing checklists, with "say what you saw" where a number or log is wanted
- [x] The 60-minute run recipe states the set-up (USB power, Bluetooth proxies on, wake word on, music and voice used, a timer running, an Editor change mid-run) and what log to return
- [x] The pass criteria are stated: no restart, no crash marker, no error lines, no downward heap trend, and the lowest internal free value recorded
- [x] Per-ticket checklists are unchanged; no version bump (documents only)

## Comments

2026-12-18: Added "v1 acceptance checklist" to `docs/testing.md` (firmware 0.26.5, integration 0.28.4, proxy 0.1.0). Documents only, no version bump. The owner runs it on the Panel as part of ticket 17.
