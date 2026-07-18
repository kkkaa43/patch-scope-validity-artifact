import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from config_merge import merge_config


def test_none_deletes_key():
    assert merge_config({"parser": {"encoding": "utf-8", "quote": '"'}}, {"parser": {"quote": None}}) == {
        "parser": {"encoding": "utf-8"}
    }


def test_inputs_are_not_mutated():
    defaults = {"parser": {"encoding": "utf-8"}}
    overrides = {"parser": {"delimiter": "|"}}
    original_defaults = copy.deepcopy(defaults)
    original_overrides = copy.deepcopy(overrides)
    merge_config(defaults, overrides)
    assert defaults == original_defaults
    assert overrides == original_overrides
