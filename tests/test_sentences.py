"""Ticket 28: the shipped sentences file stays generic, so choosing a Voice list never means editing it."""

from pathlib import Path

import yaml

FILE = Path(__file__).parent.parent / "custom_sentences" / "en" / "voice_list.yaml"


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
