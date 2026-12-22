# The Voice list is set by the integration through an alias

The owner picks the Voice list in a Panel's options, and the integration gives that to-do entity the Assist alias "list" and exposes it to Assist, so spoken "put milk on the list" reaches it. The sentences files stay generic (`{name}` slot, no list name), so the choice lives in Home Assistant, not in the files the owner copies into `/config`.

## Considered Options

- **Docs only**: the owner adds the alias and exposure by hand in Home Assistant. Nothing in the integration touches an entity it does not own, but the setup is easy to get wrong and invisible from the Panel's options.
- **Hardcode a list name in the sentences**: simplest, but wrong for an owner whose list is not the built-in one (for example a list synced from an online account).

## Consequences

- The integration edits an entity it does not own. It adds only the alias "list" and the Assist exposure, keeps any aliases already there, and removes only what it added (list changed or cleared, Panel deleted).
- It refuses, naming the entity, when another entity already carries the alias "list" that it did not add, or when a different Panel already chose another list. The alias is global to the home, so there is one Voice list per home.
- Only "list" is added, never "shopping list", so "the shopping list" keeps meaning Home Assistant's built-in list.
- Any future option that edits other entities' registry settings should be checked against this decision.
