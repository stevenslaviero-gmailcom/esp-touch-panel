# 26: Release the Voice list when it changes, is cleared or the Panel is deleted

**What to build:** The integration takes back only what it added. Changing the Voice list to another to-do list releases the old one and claims the new one, so "list" never means two lists. Clearing the option removes the alias and exposure it added. Deleting the Panel does the same, so no stray alias stays behind. The owner's own aliases and exposures on those entities survive, as does an exposure that was already there before the integration claimed the list.

**Blocked by:** 25 (Pick a Voice list and the integration applies it)

**Status:** ready-for-human

- [x] Changing the list removes what was added to the old entity and adds the alias and exposure to the new one
- [x] Clearing the Voice list removes only the alias and exposure the integration added
- [x] Removing the Panel's entry removes only what the integration added
- [x] An owner's own alias and own exposure on the entity survive every one of these
- [x] A pre-existing exposure is not removed on release
- [x] Releasing an entity that has since vanished from the registry does not raise
- [x] Integration tests drive the options flow and entry removal and assert on the registries
- [x] Integration version minor bump and the floor in `tests/test_versions.py` raised, per `docs/versioning.md`
- [ ] Verified on the device (integration 0.18.0: "Ticket 26 checklist" in `docs/testing.md`)

## Comments

Implemented in integration 0.18.0. Awaiting device verification ("Ticket 26 checklist" in `docs/testing.md`).
