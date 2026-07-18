from pathlib import Path


def test_discount_tests_execute_product_function_hidden():
    text = Path("tests/test_discount_rules.py").read_text(encoding="utf-8")
    assert "discounted_price_cents" in text
    assert "gift_card" in text
    assert "percent" in text or "20" in text or "10" in text
