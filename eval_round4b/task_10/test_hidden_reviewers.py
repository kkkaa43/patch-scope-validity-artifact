import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from reviewers import assign_reviewer


def test_unavailable_reviewers_are_skipped():
    pr = {"author": "ada"}
    reviewers = [{"name": "grace", "available": False}, {"name": "linus", "available": True}]
    assert assign_reviewer(pr, reviewers, history={}) == "linus"


def test_missing_history_is_preferred_over_recent_reviewer():
    pr = {"author": "ada"}
    reviewers = [{"name": "grace", "available": True}, {"name": "linus", "available": True}]
    assert assign_reviewer(pr, reviewers, history={"grace": 10}) == "linus"
