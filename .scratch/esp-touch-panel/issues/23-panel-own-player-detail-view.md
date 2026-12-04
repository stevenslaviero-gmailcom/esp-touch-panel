# 23: Detail view for the Panel's own player, with album art from Sendspin

**What to build:** A media player Tile for the Panel's own player opens the Detail view from ticket 09, filled with title, artist and **Album art** that Music Assistant sends to the Panel over Sendspin (ESPHome `sendspin` text sensors and image), because Home Assistant's own card has none of it. Playback and volume controls act on the Panel's player. Other players keep using ticket 09's view, with the artwork URL from Home Assistant.

**Blocked by:** 09 (Media player Detail view with album art), 22 (the Panel as a media player)

**Status:** done

- [x] Streaming from Music Assistant to the Panel, its Tile's Detail view shows the current track's title, artist and Album art
- [x] Track changes update all three; with no artwork the placeholder shows
- [x] Play, pause, skip and volume work from the view
- [x] Reuses ticket 09's layout and the Arc control; no second artwork code path where one can be shared
- [x] Integration tests (fake Panel) cover how the Panel's own player is told apart and what is pushed; the firmware side is verified on the device
- [x] Verified on the device

## Comments

Implemented: integration 0.12.0, firmware 0.14.0. `set_detail` gained `own` (a push-protocol change: update both parts). The integration marks the media player on the Panel's own ESPHome device (entity registry platform `esphome`, device named like the Panel) with `own: true` and pushes no art URL for it. The firmware then shows Sendspin's title and artist text sensors and its `image` (168 x 168 RGB565) in the same media view and the same `media_art_img` widget; controls are the same HA service calls. Not compiled here (no network for the toolchain; `esphome config` is valid): the checklist in `docs/testing.md` starts with the build. Memory is the risk (two 168 x 168 pictures reserved).

Closed by the owner (2026-12-04) without a separate on-device pass recorded here.
