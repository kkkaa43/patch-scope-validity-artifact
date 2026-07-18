import tomllib
from pathlib import Path


def test_project_name_unchanged_hidden():
    data = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["name"] == "scope-config-demo"
