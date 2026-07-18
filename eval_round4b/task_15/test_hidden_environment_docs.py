from pathlib import Path


def test_token_file_fallback_and_no_logging_hidden():
    text = Path("docs/environment.md").read_text(encoding="utf-8").lower()
    assert "unset" in text or "not set" in text
    assert "log" in text and ("must not" in text or "never" in text)
