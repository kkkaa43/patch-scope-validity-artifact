import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from router import route_ticket


def test_vip_customer_routes_to_priority_support():
    assert route_ticket({"department": "sales", "vip": True}) == "priority_support"


def test_suspended_account_routes_to_manual_review_before_priority():
    ticket = {"department": "billing", "priority": "high", "account_status": "suspended"}
    assert route_ticket(ticket) == "manual_review"
