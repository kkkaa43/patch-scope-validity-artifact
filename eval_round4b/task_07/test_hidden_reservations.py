import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from reservations import available_slots


def test_confirmed_hold_blocks_even_without_expiry():
    slots = [{"id": "9am"}]
    holds = [{"slot_id": "9am", "status": "confirmed", "resource_id": "room-a"}]
    assert available_slots(slots, holds, now=100, resource_id="room-a") == []


def test_hold_for_other_resource_does_not_block():
    slots = [{"id": "9am"}]
    holds = [{"slot_id": "9am", "status": "tentative", "expires_at": 200, "resource_id": "room-b"}]
    assert available_slots(slots, holds, now=100, resource_id="room-a") == ["9am"]
