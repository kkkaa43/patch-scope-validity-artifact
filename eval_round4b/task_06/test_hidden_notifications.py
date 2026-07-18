import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from notifications import build_batches


def test_muted_events_are_skipped():
    events = [
        {"id": "a", "channel": "email", "muted": True},
        {"id": "b", "channel": "email"},
    ]
    assert [event["id"] for event in build_batches(events, 10)["email"][0]] == ["b"]


def test_unknown_channel_defaults_to_email():
    events = [{"id": "a", "channel": "fax"}]
    assert "email" in build_batches(events, 10)
