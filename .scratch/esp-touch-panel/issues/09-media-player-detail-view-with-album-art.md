# 09: Media player Detail view with album art

**What to build:** A media player Tile opens a Detail view showing the **Album art** of what is playing, with playback and volume controls. The layout was redesigned (2026-12-04, after the first on-device look): the artwork sits in the middle on a plain dark background (a blurred background was tried and dropped, see ADR 0005); track and artist at the top; a track bar with elapsed and total time that can be dragged to seek; Prev / Play-Pause / Next buttons; volume with `-` / `+`, a bar and a number. The Arc control is no longer used here. Preview: `docs/mockups/media-player-detail.html`.

(This ticket was first read as Home Assistant `cover` entities, blinds and garage doors, with a position control. "Cover" here always meant the album cover; that reading was dropped and its code removed.)

**Blocked by:** 08 (Detail view framework with the climate Tile), 19 (Arc control, reused for the volume)

**Status:** done

- [x] The media player Detail view shows the Album art of the current track, and updates it when the track changes
- [x] It can play, pause, skip and change volume, and shows what is playing (title and artist)
- [x] It reflects state changed elsewhere
- [x] With no artwork (or a player that is off) it shows a placeholder, not an error
- [x] Integration tests (fake Panel) cover the pushed artwork URL, state and service calls
- [x] The view has a track bar with times that moves by itself and can seek, and transport buttons (integration tests: position, length, seekable, `media_seek`)
- [x] Verified on the device (firmware 0.13.6, integration 0.11.0)

## Comments

Implemented: integration 0.10.0, firmware 0.10.0; rebuilt test-first (integration 0.10.1, firmware unchanged at 0.12.4); design in `docs/adr/0005-album-art-fetched-by-the-panel.md`. `set_detail` gained the `art` variable (the artwork's URL, empty for none): a push-protocol change, update both parts together. The integration builds the URL from `entity_picture_local` or `entity_picture` with the internal URL in front; the firmware downloads it with `online_image` (scaled to fit 150 x 150, double-buffered) and draws it inside the volume ring. Choices to confirm on the device: `-` / `+` step the volume 5%; an off player shows one `Turn on` button; the volume reads small at the top of the ring and the title and artist sit in the gap below it. Risks: very large or progressive JPEGs, and memory. Checklist in `docs/testing.md`; not yet verified on the device.

Rebuilt test-first and redesigned: integration 0.11.0, firmware 0.13.0 (see `docs/testing.md`). `set_detail` gained `track`, `artist`, `position`, `duration`, `seekable`; `note` is no longer used for media players; the Panel sends a new detail action `seek` (value in seconds). On the device (firmware 0.13.3) the layout looked right and music played, but the blurred background made LVGL flood the log and was dropped (firmware 0.13.4). Same build also crashed on a Screenshot taken while heap was short; the Screenshot now checks for free memory first.
