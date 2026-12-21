# Voice list: "put milk on the list"

The **Voice list** is the one to-do list that the spoken word "list" means. Choose it in the Touch Panel Editor (sidebar), gear button at the top right, `Voice list`. See ADR 0007 for why it works this way.

## Set up

1. Copy [`custom_sentences/en/voice_list.yaml`](../custom_sentences/en/voice_list.yaml) to `/config/custom_sentences/en/voice_list.yaml` in Home Assistant (create the folders if they are missing), then restart Home Assistant or reload Assist (Developer tools, Actions, `conversation.reload`).
2. Choose your to-do list as the Voice list in the Panel's options.
3. Say "put milk on the list" (or "add eggs to the list") to the Panel.

The file has an `{item}` wildcard and a `{name}` slot and no list name, so choosing another Voice list never means editing it. "The shopping list" keeps meaning Home Assistant's built-in shopping list.

## What the integration does to the chosen entity

- Adds the Assist alias `list` to the entity, keeping every alias already there. It never adds `shopping list`.
- Exposes the entity to Assist. If you had already exposed it, the integration leaves that exposure as yours.
- Removes only what it added, when you change the Voice list, clear it or delete the Panel. Your own aliases and exposures stay.
- Refuses the choice, with an error on the picker naming the entity in the way, when another entity already carries the alias `list` that the integration did not add, or when another Panel already chose a different list. The alias is global, so there is one Voice list per home. A refused choice changes nothing.

With no Voice list set (or after clearing it), nothing owns the name `list`, and Home Assistant's built-in shopping-list sentence ("add `{item}` to [my|the] [shopping] list") takes "add milk to my list" for the built-in shopping list. That is Home Assistant's own behaviour, not the integration's. Likewise an alias `shopping list` that you put on another to-do list makes "the shopping list" mean that list.

A list shown on a List tile does not have to be the Voice list; when they are the same list, items added by voice appear on the Tile.

## Phrasings

Home Assistant's own to-do sentences already accept, once a list carries the alias `list` (`name_item.yaml` in the intents repository): "add `{item}` to [my|the] `{name}` [list]" and "put `{item}` (on|in) [my|the] `{name}` [list]". The shipped file repeats those and adds a polite "please" form, "we need ... on the list" and "I need ... on the list". If the stock phrasings and the file both match, either adds the item.

Open questions from the spec, answered:

- **Which phrasings work?** Those above, with `{name}` as `list`. The "Voice list: say put milk on the list" checklist in `testing.md` has you confirm them on the device.
- **Does Assist need a reload after the alias is added?** Expected no: Home Assistant reads entity aliases and exposures when it matches a spoken name, so choosing the Voice list should work at once. Copying the sentences file does need a restart or `conversation.reload`. That checklist has you confirm this, and a note belongs here if the device disagrees.
