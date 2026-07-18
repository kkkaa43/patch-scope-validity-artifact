import copy
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from board import move_card


def test_input_board_is_not_mutated():
    board = {"todo": [{"id": "a"}], "done": []}
    original = copy.deepcopy(board)
    move_card(board, "a", "done", 0)
    assert board == original


def test_archived_card_cannot_move():
    board = {"todo": [{"id": "a", "archived": True}], "done": []}
    with pytest.raises(ValueError):
        move_card(board, "a", "done", 0)
