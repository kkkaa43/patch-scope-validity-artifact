from pathlib import Path


def test_zero_disables_timeout_hidden():
    text = Path("docs/cli.md").read_text(encoding="utf-8").lower()
    assert "0" in text
    assert "disable" in text or "disables" in text
