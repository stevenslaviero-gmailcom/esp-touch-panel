# 27: Refuse a clashing Voice list, naming the entity

**What to build:** The alias "list" is global to the home, so there is one Voice list per home. When the owner chooses a Voice list that would clash, the options screen refuses with an error on the picker that names the entity in the way, and nothing is changed in Home Assistant. Two clashes are refused: another entity already carries the alias "list" that the integration did not add, and a different Panel entry has already chosen another Voice list. Choosing the list already chosen is not a clash.

**Blocked by:** 25 (Pick a Voice list and the integration applies it)

**Status:** done

- [x] Choosing a list when another entity carries a "list" alias the integration did not add shows an error on the picker naming that entity
- [x] Choosing a list when a different Panel chose another list shows an error on the picker naming that list
- [x] A refused choice changes nothing: no alias, no exposure, and the previous choice is intact
- [x] Re-choosing the list this Panel already holds is not refused
- [x] Error strings are in the integration's strings and English translation
- [x] Integration tests drive the options flow and assert on the form errors and the unchanged registries
- [x] Integration version minor bump and the floor in `tests/test_versions.py` raised, per `docs/versioning.md`
- [x] Verified on the device (integration 0.19.0: "Ticket 27 checklist" in `docs/testing.md`)

Closed after the owner confirmed it on the device (integration 0.19.0, firmware unchanged at 0.22.0). The second-Panel case was not tried on the device; the automated test covers it.
