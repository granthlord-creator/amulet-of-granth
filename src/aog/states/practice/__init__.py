"""
Classes or Structs:
    None

Purpose:
    This package runs the practice floor, where new players learn by doing.
    The rest of the game only needs its two screens.
    The lessons live in a package of their own.

Description:
    PracticeLoadingState builds the floor in the background and opens PracticePlayingState.
    The floor itself is drawn in practice.json.
    StateFactory creates both screens.
"""

from __future__ import annotations

from aog.states.practice.practice_loading_state import PracticeLoadingState
from aog.states.practice.practice_playing_state import PracticePlayingState

__all__ = ["PracticeLoadingState", "PracticePlayingState"]
