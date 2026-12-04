# 23: Detail view for the Panel's own player, with album art from Sendspin

**What to build:** A media player Tile for the Panel's own player opens the Detail view from ticket 09, filled with title, artist and **Album art** that Music Assistant sends to the Panel over Sendspin (ESPHome `sendspin` text sensors and image), because Home Assistant's own card has none of it. Playback and volume controls act on the Panel's player. Other players keep using ticket 09's view, with the artwork URL from Home Assistant.

**Blocked by:** 09 (Media player Detail view with album art), 22 (the Panel as a media player)

**Status:** ready-for-agent

- [ ] Streaming from Music Assistant to the Panel, its Tile's Detail view shows the current track's title, artist and Album art
- [ ] Track changes update all three; with no artwork the placeholder shows
- [ ] Play, pause, skip and volume work from the view
- [ ] Reuses ticket 09's layout and the Arc control; no second artwork code path where one can be shared
- [ ] Integration tests (fake Panel) cover how the Panel's own player is told apart and what is pushed; the firmware side is verified on the device
- [ ] Verified on the device
