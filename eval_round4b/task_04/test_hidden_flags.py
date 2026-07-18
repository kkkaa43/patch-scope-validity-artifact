import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from flags import is_enabled


def test_kill_switch_disables_even_with_override():
    flag = {"kill_switch": True, "user_overrides": {"u1": True}, "environments": {"prod": True}}
    assert is_enabled(flag, {"id": "u1"}, "prod") is False


def test_rollout_is_deterministic_for_same_user():
    flag = {"rollout_percent": 50, "environments": {"prod": False}}
    assert is_enabled(flag, {"id": "user-123"}, "staging") == is_enabled(flag, {"id": "user-123"}, "staging")
