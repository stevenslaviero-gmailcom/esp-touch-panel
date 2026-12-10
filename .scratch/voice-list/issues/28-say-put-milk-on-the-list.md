# 28: Say "put milk on the list": sentences file, docs and on-device check

**What to build:** The owner copies one generic custom sentences file into `/config`, chooses a Voice list in the Panel's options, and can then say "put milk on the list" (and similar phrasings such as "add eggs to the list") to the Panel and have it land on that to-do list. The file has a `{name}` slot and no list name, so changing the Voice list never means changing the file; "the shopping list" keeps meaning Home Assistant's built-in list. A short docs note says where to copy the file and what the integration does to the chosen entity (adds the alias "list" and the Assist exposure, keeps what was there, removes only what it added, refuses on a clash). The ticket ends with an on-device pass of the whole feature, which also settles the open questions in the spec: which phrasings the stock to-do intent accepts with the slot and the alias, and whether Assist needs a reload after the alias is added. Copy the slot syntax from the intents repo rather than guessing. Docs and sentences only, so no version bump.

**Blocked by:** 25 (Pick a Voice list), 26 (Release the Voice list), 27 (Refuse a clashing Voice list)

**Status:** done

- [x] A generic sentences file ships with a `{name}` slot and no list name, with the owner's copy-to-`/config` step documented
- [x] A short docs note covers the integration's edits to the chosen entity and the one-Voice-list-per-home rule
- [x] `docs/testing.md` has a `## Voice list ticket 28 checklist (...)` section, added in the same commit, naming the integration version to install (no firmware change); it covers "put milk on the list", other phrasings, "the shopping list" unchanged, changing and clearing the list, a refusal, and the List tile showing the item when bound to the same list
- [x] The spec's two open questions (accepted phrasings, Assist reload) are answered in the docs
- [x] Ticket 16's "added to the shopping list by voice" item is noted as met by this feature plus the List tile
- [x] Verified on the device (integration 0.19.0: "Voice list ticket 28 checklist" in `docs/testing.md`)

Closed on the owner's word after trying it on the device (integration 0.19.0, firmware unchanged at 0.22.0). Findings: the stock to-do sentences accept the phrasings (an owner-made `shopping list` alias on another list takes that name over); with no Voice list, Home Assistant's built-in shopping-list sentence takes "my list"; no Assist reload was needed after the alias changed.
