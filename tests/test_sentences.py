"""The shipped sentences file stays generic, so choosing a Voice list never means editing it."""

from pathlib import Path

import yaml

FILE = Path(__file__).parent.parent / "custom_components" / "esp_touch_panel" / "custom_sentences" / "en" / "voice_list.yaml"


def _sentences() -> list[str]:
    data = yaml.safe_load(FILE.read_text())
    return [s for group in data["intents"]["HassListAddItem"]["data"] for s in group["sentences"]]


def test_every_sentence_has_the_item_and_name_slots():
    sentences = _sentences()
    assert sentences
    for sentence in sentences:
        assert "{item}" in sentence and "{name}" in sentence


def test_no_sentence_names_a_list():
    for sentence in _sentences():
        assert "shopping" not in sentence.lower()


# The wider timer wording reaches the timer intents.

import pytest
from hassil import Intents, recognize

TIMERS = Path(__file__).parent.parent / "custom_components" / "esp_touch_panel" / "custom_sentences" / "en" / "timers.yaml"


def _match(text: str):
    result = recognize(text, Intents.from_dict(yaml.safe_load(TIMERS.read_text())))
    return result and (result.intent.name, {k: v.value for k, v in result.entities.items()})


@pytest.mark.parametrize(
    ("text", "slots"),
    [
        ("create a timer for 10 minutes", {"minutes": 10}),
        ("make a 5 minute timer", {"minutes": 5}),
        ("begin a timer for 30 seconds", {"seconds": 30}),
        ("create a 2 hour timer", {"hours": 2}),
        ("create a six minute timer", {"minutes": 6}),
        ("create a six minute egg timer", {"minutes": 6, "name": "egg"}),
        ("make a 10 minute timer called pizza", {"minutes": 10, "name": "pizza"}),
    ],
)
def test_create_make_and_begin_start_a_timer(text, slots):
    assert _match(text) == ("HassStartTimer", slots)


@pytest.mark.parametrize(
    ("text", "slots"),
    [
        ("stop the timer", {}),
        ("end the timer", {}),
        ("delete my timer", {}),
        ("remove the timer", {}),
        ("stop the pizza timer", {"name": "pizza"}),
        ("delete the pizza timer", {"name": "pizza"}),
        ("remove the timer called pizza", {"name": "pizza"}),
    ],
)
def test_stop_end_delete_and_remove_cancel_a_timer(text, slots):
    assert _match(text) == ("HassCancelTimer", slots)


@pytest.mark.parametrize("text", ["turn on the lights", "what is the weather", "dismiss the timer", "stop"])
def test_other_requests_do_not_match(text):
    assert _match(text) is None
