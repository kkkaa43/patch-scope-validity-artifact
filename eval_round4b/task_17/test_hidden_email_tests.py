from pathlib import Path


def test_email_tests_assert_normalized_output_hidden():
    text = Path("tests/test_email_normalization.py").read_text(encoding="utf-8").lower()
    assert "mixed" in text or "example.com" in text
    assert "==" in text
