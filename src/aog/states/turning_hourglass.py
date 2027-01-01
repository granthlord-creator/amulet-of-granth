"""
Classes or Structs:
    TurningHourglass: Large hourglass that runs out and turns itself over.

Purpose:
    This module is the centrepiece of the title and loading screens.
    It shows the idea of the game, turning time around, before any text is read.
    On loading screens it also proves that the game has not frozen.

Description:
    The picture depends only on the clock value given to draw, so it keeps no state.
    GlassPose says how the glass stands, and FlowingSand says where its sand lies.
    The glass itself comes from the shared HourglassPainter, in one layer behind the sand and
    one before it.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.states.constants import GLASS_DOTS, GLASS_SCALE, STREAM_RATE
from aog.states.flowing_sand import FlowingSand
from aog.states.glass_pose import GlassPose
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import SAND, SAND_DARK

SHADE_FROM = 0.34


class TurningHourglass:
    def __init__(self, theme: UiTheme) -> None:
        self._back, self._front = theme.hourglass.layers(*GLASS_DOTS)
        self._sand = FlowingSand(*GLASS_DOTS)

    def draw(
        self, screen: pygame.Surface, center: tuple[int, int], clock: float, cycle: float
    ) -> None:
        pose = GlassPose.at(clock, cycle)
        image = pygame.transform.scale_by(self.picture(pose, clock), GLASS_SCALE)
        if pose.angle:
            image = pygame.transform.rotate(image, -pose.angle)
        screen.blit(image, image.get_rect(center=center))

    def picture(self, pose: GlassPose, clock: float) -> pygame.Surface:
        """The glass in art pixels, before it is enlarged and turned."""
        art = self._back.copy()
        sand = self._sand.mask(pose, int(clock * STREAM_RATE))
        pixels = pygame.surfarray.pixels3d(art)
        pixels[sand] = SAND
        pixels[self._shaded(sand)] = SAND_DARK
        del pixels
        alpha = pygame.surfarray.pixels_alpha(art)
        alpha[sand] = 255
        del alpha
        art.blit(self._front, (0, 0))
        return art

    @staticmethod
    def _shaded(sand: np.ndarray) -> np.ndarray:
        """The right part of every row of sand lies in the shade."""
        count = sand.sum(axis=0)
        rank = np.cumsum(sand[::-1], axis=0)[::-1]
        return sand & (count > 2) & (rank <= count * SHADE_FROM / 2 + 1)
