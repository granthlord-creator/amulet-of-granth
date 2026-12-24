"""
Classes or Structs:
    None

Purpose:
    This package holds the screens of the game, from booting to playing.
    Each screen is a State that handles input, updates and draws itself.
    The GameStateMachine runs exactly one of them at a time.

Description:
    BaseGameState is the abstract State and StateFactory builds the concrete ones.
    Screens move to other screens through the StateFactoryProtocol to avoid import cycles.
    Slow work such as loading content or saving runs on the TaskRunner while screens keep drawing.
"""

from __future__ import annotations

from aog.states.base_game_state import BaseGameState
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory import StateFactory

__all__ = ["BaseGameState", "GameStateMachine", "StateFactory"]
