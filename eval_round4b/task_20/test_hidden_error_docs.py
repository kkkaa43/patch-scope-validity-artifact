from pathlib import Path


def test_auth_failed_documented_hidden():
    text = Path("docs/errors.md").read_text(encoding="utf-8").lower()
    assert "auth_failed" in text
    assert "401" in text
    assert "not retryable" in text
