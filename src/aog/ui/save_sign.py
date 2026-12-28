"""
Classes or Structs:
    SaveSign: Small hourglass that shows for a moment that the run was saved.

Purpose:
    This module tells the player that their run is safe.
    The game saves by itself on every floor, and a silent save would earn no trust.
    The sign is small and fades, so it never gets in the way.

Description:
    SaveSign draws beside the buttons under the clock, where nothing else stands.
    The RunSaver counts the time down, and the last part of it fades the sign out.
    It is drawn on its own layer, so fading never touches the picture below.
"""

from __future__ import annotations

import pygame

from aog.ui.theme import UiTheme
from aog.ui.theme.constants import SAND

PLACE = (186, 100)
SIZE = (90, 28)
GLASS_SIZE = (11, 14)
FADE_TIME = 0.6


class SaveSign:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def draw(self, screen: pygame.Surface, left: float) -> None:
        """Show the sign while there is time left on it."""
        if left <= 0:
            return
        layer = pygame.Surface(SIZE, pygame.SRCALPHA)
        glass = self._theme.hourglass.glass(*GLASS_SIZE, 1.0, 0)
        layer.blit(glass, (0, (SIZE[1] - glass.get_height()) // 2))
        self._theme.text.draw(layer, "Saved", (glass.get_width() + 8, 6), SAND)
        layer.set_alpha(round(255 * min(1.0, left / FADE_TIME)))
        screen.blit(layer, PLACE)
