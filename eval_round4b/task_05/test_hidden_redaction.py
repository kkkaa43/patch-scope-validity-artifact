import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from redaction import redact_event


def test_token_and_secret_keys_are_redacted_in_lists():
    event = {"changes": [{"api_token": "abc"}, {"secret": "xyz"}, {"count": 3}]}
    redacted = redact_event(event)
    assert redacted["changes"][0]["api_token"] == "[REDACTED]"
    assert redacted["changes"][1]["secret"] == "[REDACTED]"
    assert redacted["changes"][2]["count"] == 3


def test_original_event_is_not_mutated():
    event = {"actor": {"password": "pw"}}
    original = copy.deepcopy(event)
    redact_event(event)
    assert event == original
