"""
Classes or Structs:
    GameStateMachine: Holds the active screen and switches between screens.

Purpose:
    This module runs exactly one game screen at a time.
    Screens ask it to change to another screen or to quit the game.
    Changes happen between frames so a screen never runs half a frame after leaving.

Description:
    GameStateMachine is the Context of the State pattern.
    The change method queues the next state, and apply_pending swaps it in with enter and leave
    hooks.
    It lives on the main thread with the window and the input.
"""

from __future__ import annotations

import logging

from aog.states.base_game_state import BaseGameState

logger = logging.getLogger(__name__)


class GameStateMachine:
    def __init__(self) -> None:
        self.current: BaseGameState | None = None
        self._pending: BaseGameState | None = None
        self.running = True

    def change(self, state: BaseGameState) -> None:
        self._pending = state

    def quit(self) -> None:
        self.running = False

    def close(self) -> None:
        """Let the last screen clean up when the game ends."""
        if self.current is not None:
            self.current.leave()
            self.current = None

    def apply_pending(self) -> None:
        if self._pending is None:
            return
        state, self._pending = self._pending, None
        if self.current is not None:
            self.current.leave()
        logger.debug("state -> %s", type(state).__name__)
        self.current = state
        state.enter()
