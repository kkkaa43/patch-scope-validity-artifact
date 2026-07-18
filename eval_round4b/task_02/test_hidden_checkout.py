import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from checkout import total_cents


def test_gift_cards_are_not_discounted():
    lines = [
        {"sku": "gift-card", "snapshot_price_cents": 2500, "quantity": 1},
        {"sku": "notebook", "snapshot_price_cents": 500, "quantity": 1},
    ]
    assert total_cents(lines, discount_percent=20) == 2900


def test_invalid_quantity_raises():
    with pytest.raises(ValueError):
        total_cents([{"sku": "mug", "snapshot_price_cents": 1000, "quantity": 0}])
