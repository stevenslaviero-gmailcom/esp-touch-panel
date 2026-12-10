# 25: Pick a Voice list and the integration applies it

**What to build:** In a Panel's options menu, next to Dashboards and weather, the owner can choose a **Voice list** from an entity picker that offers only to-do lists. The choice is optional. Once chosen, the integration makes that one to-do list answer to the spoken word "list": it adds the Assist alias "list" and the Assist exposure to the entity, keeping every alias already there and any exposure the owner had already set up (it does not claim a pre-existing exposure). It records, per entity, exactly what it added, so removal can be exact in ticket 26. Applying is idempotent: it computes the wanted state and edits only the difference, so saving the options twice or reloading the integration changes nothing and never duplicates the alias. Only "list" is added, never "shopping list". Saving the Voice list keeps the Dashboards and weather options, and saving those keeps the Voice list. A stale choice (entity gone from the registry) does not stop the Panel loading: nothing is applied and a log line says why. Follows ADR 0007 and the **Voice list** term in `GLOSSARY.md`; the spec is `.scratch/voice-list/spec.md`.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] The options menu has a Voice list entry whose picker offers only to-do entities, and leaving it empty is fine
- [ ] Choosing a list adds the alias "list" and the Assist exposure to that entity, keeping existing aliases
- [ ] An exposure the owner already set is neither claimed nor altered; the integration records only what it added
- [ ] Choosing the same list again, or reloading the integration, changes nothing and does not duplicate the alias
- [ ] "shopping list" is never added as an alias
- [ ] Saving the Voice list keeps the Dashboards and weather options, and saving them keeps the Voice list
- [ ] A missing to-do entity does not stop setup (log line only)
- [ ] The choice survives a Home Assistant restart
- [ ] Strings and English translation for the new menu entry and step
- [ ] Integration tests drive the options flow and assert on the to-do entity's aliases and Assist exposure (real registries, fake to-do entities)
- [ ] Integration version minor bump and the floor in `tests/test_versions.py` raised, per `docs/versioning.md`; firmware unchanged
