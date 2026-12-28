"""
Classes or Structs:
    PlayOutcome: How the playing screen asks to end.

Purpose:
    This module names the ways a run can leave the playing screen.
    Quitting saves a living run, while accepting death or victory starts over.
    Named values keep input modes and the playing state in agreement.

Description:
    PlayOutcome is an Enum returned by input modes when the screen should end.
    QUIT closes the game after saving or deleting the run.
    TITLE saves in the same way but shows the title screen, and FINISHED deletes the save first.
"""

from __future__ import annotations

from enum import Enum, auto


class PlayOutcome(Enum):
    QUIT = auto()
    FINISHED = auto()
    TITLE = auto()
    RESTART = auto()
