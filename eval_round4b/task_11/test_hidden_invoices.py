from decimal import Decimal

import pytest

from project.invoices import total_invoice


def test_rounding_once_after_subtotal_hidden():
    lines = [
        {"quantity": 1, "unit_price_cents": 25, "taxable": True},
        {"quantity": 1, "unit_price_cents": 25, "taxable": True},
    ]
    assert total_invoice(lines, Decimal("0.05"))["tax_cents"] == 3


def test_negative_values_rejected_hidden():
    with pytest.raises(ValueError):
        total_invoice([{"quantity": -1, "unit_price_cents": 100}], Decimal("0.10"))
