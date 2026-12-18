# Timers by voice

The Panel's Timer tile shows the timers Home Assistant holds for the Panel. This page covers the wording the Panel understands, how to cancel one, what is lost on a restart, and what to try when a request is slow or fails.

## Set up

1. Copy [`custom_sentences/en/timers.yaml`](../custom_sentences/en/timers.yaml) to `/config/custom_sentences/en/timers.yaml` in Home Assistant (create the folders if they are missing).
2. Reload Assist: Developer tools, Actions, `conversation.reload` (or restart Home Assistant).

The file adds wording beside Home Assistant's own; nothing built in is changed. English only.

| Say | Meaning |
|---|---|
| "create / make / begin a six minute timer", "... a timer for 10 minutes" | Start a timer (hours, minutes or seconds) |
| "create a six minute egg timer", "make a 10 minute timer called pizza" | Start a named timer |
| "stop / end / delete / remove the timer" | Cancel the timer |
| "delete the pizza timer", "stop the timer called pizza" | Cancel the named timer |

Home Assistant's own "set / start a timer" and "cancel the timer" wording keeps working. "Stop the timer" with no name follows Home Assistant's rule: it cancels when there is exactly one timer, otherwise it asks which. No phrase dismisses the finished-timer alert; touch the screen.

## Cancel by the exact name

Cancelling by name needs the name Home Assistant stored, which can differ from what you said (especially if the conversation agent created the timer). Read the name off the Timer tile and say that: "delete the egg timer". A mismatch shows in the Home Assistant log as `Timer not found: name=...`.

## What is lost

- Timers are lost when the Panel reboots: Home Assistant keeps timers in memory and the Panel keeps nothing across a reboot.
- After a Home Assistant restart the Panel can keep showing a countdown that Home Assistant no longer has, so cancelling it says not found. This is accepted for now.

## If a request is slow or fails

A request that matches none of the sentences goes to the conversation agent, which is much slower than a timer sentence. If you use Ollama:

- Untick any MCP tool sets on the Ollama agent if you see `Error getting LLM API ... Unauthorized`.
- Check the model is loaded and sized sensibly with `ollama ps`.
- Use a context window of 8192 or more and a model that supports tools.
- Expose fewer entities to the agent.
- If speech is misheard ("Create a six minute."), try a bigger Whisper model.

See Home Assistant's [Ollama integration](https://www.home-assistant.io/integrations/ollama/), its [Assist timers](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/) and [Whisper](https://www.home-assistant.io/integrations/wyoming/) pages, and [Ollama's docs](https://github.com/ollama/ollama/tree/main/docs), rather than copies of them here.
