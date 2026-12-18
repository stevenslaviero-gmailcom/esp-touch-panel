# Notes: follow-ups from ticket 15 (Timer tile), for turning into tickets later

Raised while testing ticket 15 on the device (firmware 0.21.0, integration 0.15.0). Not tickets yet.

## 1. Wider voice vocabulary for timers

- Built-in timer commands only understand "set"/"start" and "cancel". "Create a six minute egg timer" and "stop the timer" are not matched, so they fall through to Ollama (slow, and it hung for about 2 minutes: `Error: satellite_abort`).
- "Set ... timer" and "cancel the <name> timer" with the built-in wording worked, including a custom name.
- Idea: add custom sentences in Home Assistant (`/config/custom_sentences/en/timers.yaml`) mapping extra verbs (create, make, begin; stop, end, delete, remove) onto the `HassStartTimer` and `HassCancelTimer` intents. Copy the slot syntax from the intents repo (`sentences/en/HassStartTimer.yaml`) rather than guessing.
- Not code in this repo: could be a docs page (`docs/`) with a ready-made sentences file, plus a line in `docs/testing.md`.
- Speech-to-text mishears ("Create a six minute.") are a separate cause: try a bigger Whisper model.

## 2. Cancel by name needs the exact stored name

- `Timer not found: name=pizza, ... device_id=<the Panel>` appeared in the Home Assistant log: the Panel was identified, but no timer had that name. The stored name can differ from what was said, especially when Ollama created it.
- Document: read the name off the Timer tile and cancel with it.
- Maybe: show the name exactly as Home Assistant stores it, and say so in docs.

## 3. Ollama as the conversation agent

- Error `Error getting LLM API [...]: Unauthorized` came from MCP tool sets selected on the Ollama agent, not from Ollama. Fixed by unticking them.
- Slow or hanging requests when the built-in commands do not match: check `ollama ps`, context window 8192 or more, a model that supports tools (qwen2.5/qwen3 7B+, llama3.1 8B), fewer exposed entities.
- Worth a short "voice setup" doc.

## 4. Pressing the key while a request is thinking cancels it

- Seen in the log: `User key` during `Intent started` aborts the pending request and starts a new one. Expected from ticket 13, but it made slow Ollama requests look broken. Maybe the Listening screen should make the "thinking" state clearer, or the key should be ignored while thinking.

## 5. Timers are lost on a Panel reboot, Wi-Fi drop or Home Assistant restart

- Home Assistant keeps timers in memory only; the Panel counts down itself and keeps nothing across a reboot.
- After a Home Assistant restart the Panel can show a countdown Home Assistant no longer has (so "cancel" says not found).
- Decide on purpose whether to do anything (resync, clear the Tile when Home Assistant reconnects, or accept).

## 6. Decisions to confirm on the device (from the ticket 15 reviews)

- The alert re-chimes every 4 s for up to 2 minutes (the ticket only says "a chime"). Keep, or one chime?
- The screen stays awake only while chiming (about 2 minutes), then may dim; the alert stays until touched.
- Timer tile text: "Timers" plus up to 3 lines plus "+N more" may not fit a small Tile; check on a 2x2 layout.
- Dismiss is on release, so a finger still down from an earlier touch could dismiss an alert unseen.
- Brief flash of "Timers" with an empty value is possible when a Dashboard switch re-sends the Tiles (set_tile runs before the countdown is redrawn).
- The Timer tile label "Timers" lives in both the integration and the firmware; they can drift.

## 7. Small code cleanups noted by the review (low priority)

- A helper like `is_entity_tile()` for the repeated `e != TIMER_TILE` checks (the next non-entity Tile, the List tile, would otherwise touch six places).
- The firmware's `1..4` Tile bounds and the repeated `labels[]` array.
- `connect_without_timer_tile()` in the test fake is a thin wrapper over `connect(timer_tile=False)`.

## Comments

- 2026-12-16: Grilled. Ticket 15 is verified on the device (its checklist is fully ticked), so the old "Still open on ticket 15" section is removed. Decisions:
  1. Wider vocabulary: ticket 38 (`issues/38-wider-timer-vocabulary.md`).
  2. Cancel by exact name: docs only, in `docs/timers.md` (ticket 38).
  3. Ollama and Whisper advice: a section in `docs/timers.md` (ticket 38).
  4. Key press while thinking: keep as built. Closed.
  5. Timers lost on reboot or Home Assistant restart: accept and document in `docs/timers.md` (ticket 38). Revisit only if it bites.
  6. Chime, awake-while-chiming and the small edge cases: keep as built. Closed.
  7. Code cleanups: no ticket; done opportunistically when a ticket touches those lines. Closed.
