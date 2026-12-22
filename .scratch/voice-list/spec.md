Status: ready-for-agent

# Voice list

Vocabulary follows `GLOSSARY.md` (see **Voice list**, **List tile**, **Panel**). The mechanism is decided in ADR 0007 (the integration sets the Voice list through an Assist alias) and is not reopened here. This is the voice half of ticket 16 (List tile and shopping list), pulled out so it can be built and verified on its own.

## Problem Statement

I want to say "put milk on the list" to the Panel and have it land on my to-do list. Home Assistant's built-in voice only understands "the shopping list", and my list is not always that one (it may be a list synced from an online account, or a list I named myself). Today I would have to add an Assist alias and an exposure to my to-do entity by hand in Home Assistant, which is easy to get wrong and is invisible from the Panel's own settings. I also do not want to edit sentence files every time I change which list I mean.

## Solution

In the Panel's options I pick my Voice list from a list of my to-do entities. The integration then makes that one to-do list answer to the spoken word "list": it adds the Assist alias "list" to the entity and exposes it to Assist, keeping everything already there. The sentences files I copy into `/config` stay generic (a `{name}` slot, no list name), so changing my choice never means changing files. If I clear the choice or delete the Panel, the integration takes back only what it added. If the choice would clash with something else (another entity already called "list", or another Panel already chose a different list), the integration refuses and tells me which entity is in the way.

## User Stories

1. As the owner, I want to pick my Voice list in the Panel's options, so that "the list" means the list I actually use.
2. As the owner, I want the picker to offer only to-do lists, so that I cannot choose something that cannot hold items.
3. As the owner, I want the Voice list to be optional, so that a Panel works fine without it.
4. As a user, I want to say "put milk on the list" and have milk added to my Voice list, so that I can add to it hands-free.
5. As a user, I want "add eggs to the list" and similar phrasings to work too, so that I do not have to remember one exact sentence.
6. As a user, I want "the shopping list" to keep meaning Home Assistant's built-in list, so that choosing a Voice list never breaks what already works.
7. As the owner, I want the integration to add only the alias "list", never "shopping list", so that it cannot hijack the built-in list's name.
8. As the owner, I want the integration to expose the chosen to-do entity to Assist for me, so that I do not have to find the exposure screen.
9. As the owner, I want the integration to keep any aliases already on that entity, so that my own names for it still work.
10. As the owner, I want the integration to keep an exposure I had already set up, so that I am not surprised by anything changing that I did myself.
11. As the owner, I want changing the Voice list to move the alias and exposure to the new list and take them off the old one, so that "list" never means two lists.
12. As the owner, I want clearing the Voice list to remove the alias and exposure the integration added, so that turning the feature off leaves nothing behind.
13. As the owner, I want deleting the Panel to remove what the integration added, so that no stray alias stays on my to-do list.
14. As the owner, I want the integration to remove only what it added, so that an alias or exposure I made myself survives.
15. As the owner, I want a refusal, naming the entity, when another entity already carries the alias "list" that the integration did not add, so that I know what to fix.
16. As the owner, I want a refusal when a different Panel already chose another Voice list, so that I understand there is one Voice list per home.
17. As the owner, I want the refusal shown in the options screen as an error on the picker, so that I see it where I made the choice.
18. As the owner, I want a refused choice to change nothing in Home Assistant, so that a half-applied setting never lingers.
19. As the owner, I want choosing the list I already chose to change nothing, so that saving the options twice is harmless.
20. As the owner, I want the choice to survive Home Assistant restarts and the integration reloading, so that I never re-pick it.
21. As the owner, I want a reload of the integration not to duplicate the alias, so that the entity's aliases stay tidy.
22. As the owner, I want the Voice list choice to appear in the Panel's settings menu next to the other options, so that I can find it.
23. As the owner, I want the existing options (Dashboards, weather) to keep working and not lose their values when I set the Voice list, so that one setting never erases another.
24. As the owner, I want the Voice list to be separate from the List tile, so that the Tile can show one list while my voice means another if I choose.
25. As the owner, I want the shipped sentences files to have no list name in them, so that the choice lives in Home Assistant and not in files I copied.
26. As the owner, I want a short note in the docs on copying the sentences files and what the integration does to the chosen entity, so that setup is not guesswork.
27. As the owner, I want an on-device checklist for saying "put milk on the list", so that I can confirm it end to end.
28. As the owner, I want a deleted or renamed to-do entity not to break the integration, so that a stale choice cannot stop the Panel loading.
29. As a user, I want items added by voice to show on the List tile when it is bound to the same list, so that the voice and touch halves agree.
30. As a maintainer, I want the rule "edits to other entities' registry settings are checked against ADR 0007" to hold, so that future options stay within the same care.

## Implementation Decisions

- A new optional Panel option holds the Voice list: one to-do entity id, chosen by an entity picker limited to the to-do domain, reached from the options menu alongside Dashboards and weather. Saving any option keeps the others' values (the existing save paths for Dashboards and weather must carry it through).
- Applying the option is the integration's job, done when the Panel's entry sets up and whenever the option changes (the entry already reloads on any option change). Applying is idempotent: it computes the wanted state and edits only the difference.
- What it adds to the chosen entity: the alias "list" (appended to the existing aliases, never replacing them) and the Assist exposure for the conversation assistant. It records, per entity, what it added (alias and/or exposure) so removal is exact. If the owner had already exposed the entity, the integration does not claim that exposure and so never removes it.
- Removal happens when the option is changed to another list (old list released, new list claimed), cleared, or the Panel's entry is removed. Only what was recorded as added is removed; the owner's own aliases and exposures stay.
- Refusals, both naming the entity involved and shown as an error on the picker in the options flow, with nothing changed: (a) another entity already carries the alias "list" that the integration did not add; (b) a different Panel entry already chose another Voice list. The alias is global to the home, so there is one Voice list per home.
- A stale choice (entity missing from the registry) is tolerated: setup still succeeds, nothing is applied, and a log line says why.
- Only "list" is added, never "shopping list". The shipped sentences files stay generic: a `{name}` slot and no list name. Where they live and how they are copied is documented, not automated.
- The entity registry's alias and the Assist exposure settings are the only things touched on an entity the integration does not own. Per ADR 0007, any future option that edits other entities' registry settings is checked against it.
- Versioning: a new capability, so the integration's minor version is bumped in the same commit and the floor in the versions test raised, per `docs/versioning.md`. The firmware is unchanged. Strings for the new menu entry, step and errors go in the integration's strings and English translation.
- The glossary term **Voice list** and ADR 0007 already exist (uncommitted) and are committed with this work.
- On-device checklist added to `docs/testing.md` as a `## Ticket NN checklist (...)` section in the same commit, naming the integration version to install (no firmware change).

## Testing Decisions

- A good test checks external behaviour at the one seam: drive the Panel's options flow as the owner would, then assert what Home Assistant shows afterwards (the to-do entity's aliases and Assist exposure, and the form errors the owner sees). It does not assert on internal bookkeeping or helper functions.
- Seam: **the options flow plus the entity and exposure registries**, with fake to-do entities and the real registries from Home Assistant's own test tooling. No new seam, and no conversation-level seam; the spoken sentence itself is checked on the device.
- Cases to cover: choosing a list adds the alias and exposure and keeps existing aliases; choosing the same list again changes nothing; changing the list moves the claim; clearing removes only what was added; removing the entry removes only what was added; an owner's own alias and own exposure survive removal; a pre-existing exposure is not claimed or removed; refusal when another entity carries "list" (names it, changes nothing); refusal when another Panel chose a different list (names it, changes nothing); a missing entity does not stop setup; saving the Voice list keeps the Dashboards and weather options and vice versa; a reload does not duplicate the alias; "shopping list" is never added.
- Prior art: `tests/test_dashboards.py` and `tests/test_timer_tile.py` drive the options flow and set up a Panel entry through `MockConfigEntry`; `tests/test_versions.py` guards the version floor.

## Out of Scope

- Running spoken sentences through Assist in automated tests (checked on the device).
- More than one Voice list per home, or per Panel (ADR 0007: one per home).
- Adding the alias "shopping list", or changing how Home Assistant's built-in list is matched.
- Writing or generating the sentences files at runtime, or changing them per owner.
- Removing items, ticking items off, or reading the list aloud by voice.
- Wider timer voice vocabulary and the other follow-ups in the ticket 15 notes.
- Changes to the Panel firmware or the List tile itself (ticket 16 covers the Tile and Detail view).

## Further Notes

- Ticket 16's checklist item "Saying that something should be added to the shopping list adds it, and it appears on the Panel" is met by this feature (via the Voice list) plus the List tile.
- Open to verify on the device: the exact phrasings the stock to-do intent accepts with the `{name}` slot and the alias "list", and whether Assist needs a reload after the alias is added.
