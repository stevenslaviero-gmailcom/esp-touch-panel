# 16: List Tile and shopping list

**What to build:** A List Tile shows a Home Assistant to-do list, such as the shopping list. Tapping it opens a Detail view where items are ticked off by touch. Adding items works by voice through Assist, with no on-screen keyboard.

**Blocked by:** 08 (Detail view framework with the climate Tile), 13 (Voice on demand with the Listening screen)

**Status:** ready-for-agent

- [ ] The List Tile shows the open items of a chosen to-do list
- [ ] The Detail view lists items and ticking one marks it done in Home Assistant
- [ ] Saying that something should be added to the shopping list adds it, and it appears on the Panel
- [ ] Changes made elsewhere update the Tile and Detail view
- [ ] Integration tests (fake Panel) cover list data and tick calls
- [ ] Verified on the device
