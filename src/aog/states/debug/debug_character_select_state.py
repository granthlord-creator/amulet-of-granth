"""
Classes or Structs:
    DebugCharacterSelectState: Race and class picker that starts the debug arena.

Purpose:
    This module lets the tester choose any race and class before entering the arena.
    It reuses the normal hero screen so the arena character matches a real one.
    Beginning leads to the arena loading screen instead of a new dungeon.

Description:
    DebugCharacterSelectState subclasses CharacterSelectState and overrides only begin and draw.
    The StateFactoryProtocol supplies the debug loading screen, so no screen imports another.
    A banner over the normal screen makes clear that this run is a debug session.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import RED, SCREEN_WIDTH
from aog.states.character_select_state import CharacterSelectState

BANNER = "DEBUG ARENA - this run is never saved"


class DebugCharacterSelectState(CharacterSelectState):
    def begin(self) -> None:
        self._machine.change(self._states.debug_loading(self.choice))

    def draw(self, screen: pygame.Surface) -> None:
        super().draw(screen)
        self._services.text.draw(screen, BANNER, (SCREEN_WIDTH // 2, 72), RED, 24, center=True)
