# 38: Wider timer vocabulary and timers doc

**What to build:** Saying "create a six minute egg timer" or "stop the timer" reaches the timer intents instead of falling through to the slow conversation agent. Add `custom_sentences/en/timers.yaml`, mapping create, make and begin onto `HassStartTimer` and stop, end, delete and remove onto `HassCancelTimer`, alongside the built-in set/start and cancel wording. Copy the slot syntax from the intents repo (`sentences/en/HassStartTimer.yaml`, `HassCancelTimer.yaml`) rather than guessing. "Stop the timer" with no name follows Home Assistant's own rule (it cancels when there is exactly one timer, else asks); nothing is redefined, and no phrasing dismisses the finished-timer alert (that stays a touch). English only, like `voice_list.yaml`. Add `docs/timers.md` covering: setup (copy the file to `/config/custom_sentences/en/`, reload Assist), cancelling by the exact name shown on the Timer tile, that timers are lost on a Panel reboot and a Home Assistant restart can leave the Panel showing a countdown Home Assistant no longer has (accepted), and an "If a request is slow or fails" section (untick MCP tool sets on the Ollama agent, check `ollama ps`, a context window of 8192 or more and a tool-capable model, a bigger Whisper model for mishearings), linking to Home Assistant's and Ollama's own docs rather than copying them. Notes: `.scratch/esp-touch-panel/notes-timers-followups.md`.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] `custom_sentences/en/timers.yaml` with the create/make/begin and stop/end/delete/remove phrasings, slot syntax copied from the intents repo
- [x] `tests/test_sentences.py` checks each phrasing matches the right intent, including a named timer and a duration such as "six minute"
- [x] `docs/timers.md` as above; the Ollama and Whisper section links out
- [x] No integration or firmware version bump (neither part changes); say so in the commit message
- [x] "Ticket 38 checklist" in `docs/testing.md` stating that no firmware or integration version needs installing: by voice on the Panel, "create a six minute egg timer", "stop the timer", and "delete the pizza timer" (a named one); a request that does not match still falls through to the conversation agent
- [ ] Verified on the device
