"""
Classes or Structs:
    None

Purpose:
    These tests check what the console achievement service prints.
    Each unlock must appear once, with its name and what it was for.
    A missing terminal must not crash the game.

Description:
    Pytest's capsys fixture reads what was printed.
    The windowed Windows build is imitated by setting sys.stdout to None.
    The real achievements json supplies the names.
"""

from __future__ import annotations

import sys

from aog.achievements import ConsoleAchievementService


def test_an_unlock_is_printed_once(capsys):
    service = ConsoleAchievementService()
    assert not service.is_unlocked("slay_grumhold")
    service.unlock("slay_grumhold")
    service.unlock("slay_grumhold")
    assert service.is_unlocked("slay_grumhold")
    expected = (
        "[Achievement] Unlocked: The Troll King Falls - Defeat Old Grumhold. (slay_grumhold)\n"
    )
    assert capsys.readouterr().out == expected


def test_no_terminal_is_no_problem(monkeypatch):
    monkeypatch.setattr(sys, "stdout", None)
    ConsoleAchievementService().unlock("slay_grumhold")
