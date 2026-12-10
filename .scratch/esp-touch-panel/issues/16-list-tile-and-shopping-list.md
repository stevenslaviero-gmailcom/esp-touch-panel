# 16: List Tile and shopping list

**What to build:** A List Tile shows a Home Assistant to-do list, such as the shopping list. Tapping it opens a Detail view where items are ticked off by touch. Adding items works by voice through Assist, with no on-screen keyboard.

**Blocked by:** 08 (Detail view framework with the climate Tile), 13 (Voice on demand with the Listening screen)

**Status:** done

- [x] The List Tile shows the open items of a chosen to-do list
- [x] The Detail view lists items and ticking one marks it done in Home Assistant
- [x] Saying that something should be added to the shopping list adds it, and it appears on the Panel (the voice half moved to the Voice list, tickets 25 to 28: met by the Voice list plus the List tile, see ticket 28)
- [x] Changes made elsewhere update the Tile and Detail view (when the number of open items changes: an item renamed in place does not change the entity's state, so it shows at the next change)
- [x] Integration tests (fake Panel) cover list data and tick calls (`tests/test_list_tile.py`)
- [x] Verified on the device (firmware 0.22.0, integration 0.16.0: "Ticket 16 checklist" in `docs/testing.md`)

## Comments

Closed after the owner confirmed it on the device (firmware 0.22.0, integration 0.16.0). Adding by voice is not part of this ticket's code: it is built and checked under the Voice list, tickets 25 to 28. Known limit: an item renamed in place does not change the list entity's state, so the Panel shows it at the next add or tick.
