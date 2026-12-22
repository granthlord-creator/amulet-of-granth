"""
Classes or Structs:
    TurningHourglass: Large hourglass that runs out and turns itself over.

Purpose:
    This module is the centrepiece of the title and loading screens.
    It shows the idea of the game, turning time around, before any text is read.
    On loading screens it also proves that the game has not frozen.

Description:
    The picture depends only on the clock value given to draw, so it keeps no state.
    Sand runs for most of a cycle, and the last part rotates the glass by half a turn.
    Art comes from the shared HourglassPainter of the UiTheme.
"""

from __future__ import annotations

import pygame

from aog.states.constants import GLASS_DOTS, GLASS_SCALE, STREAM_RATE
from aog.ui.theme import UiTheme

RUN_SHARE = 0.9


class TurningHourglass:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    @staticmethod
    def pose(clock: float, cycle: float) -> tuple[float, float]:
        """How much sand is on top, and how many degrees the glass is turned."""
        progress = clock % cycle / cycle
        if progress < RUN_SHARE:
            return 1 - progress / RUN_SHARE, 0.0
        turn = (progress - RUN_SHARE) / (1 - RUN_SHARE)
        return 0.0, turn * turn * (3 - 2 * turn) * 180

    def draw(
        self, screen: pygame.Surface, center: tuple[int, int], clock: float, cycle: float
    ) -> None:
        fill, angle = self.pose(clock, cycle)
        image = self._theme.hourglass.glass(
            *GLASS_DOTS, fill, int(clock * STREAM_RATE), GLASS_SCALE
        )
        if angle:
            image = pygame.transform.rotate(image, -angle)
        screen.blit(image, image.get_rect(center=center))
