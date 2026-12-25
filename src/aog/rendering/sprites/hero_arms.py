"""
Classes or Structs:
    HeroArms: Redraws the hero with raised or outstretched arms.

Purpose:
    Spells and bombs should come from the hero's hands.
    This module erases the hanging arms and draws them in a new place.
    It works for every outfit, because only sleeve and skin colours are needed.

Description:
    HeroArms is a stateless painter used by the HeroPainter.
    Lift expects the outlined sixteen pixel figure and returns it with new arms.
    Casting raises both hands, and throwing stretches the front arm forward.
"""

from __future__ import annotations

from collections.abc import Iterable

import pygame

from aog.core.types import Color, Point
from aog.rendering.constants import OUTLINE
from aog.rendering.hero_pose import HeroPose

ARM_ROWS = range(9, 14)
ARM_COLUMNS = (1, 2, 3, 12, 13, 14, 15)
CLEAR = (0, 0, 0, 0)


class HeroArms:
    @classmethod
    def lift(
        cls, s: pygame.Surface, pose: HeroPose, skin: Color, sleeve: Color
    ) -> pygame.Surface:
        for y in ARM_ROWS:
            for x in ARM_COLUMNS:
                s.set_at((x, y), CLEAR)
        for x in (3, 12):
            cls._dots(s, OUTLINE, ((x, y) for y in (11, 12, 13)))
        if pose is HeroPose.CAST:
            cls._cast(s, skin, sleeve)
        else:
            cls._throw(s, skin, sleeve)
        return s

    @classmethod
    def _cast(cls, s: pygame.Surface, skin: Color, sleeve: Color) -> None:
        for x, side in ((2, -1), (13, 1)):
            cls._dots(s, sleeve, ((x, y) for y in range(8, 11)))
            cls._dots(s, skin, ((x, 7), (x, 6)))
            cls._dots(s, OUTLINE, ((x + side, y) for y in range(6, 11)))
            cls._dots(s, OUTLINE, ((x, 5), (x, 11)))
        cls._dots(s, sleeve, ((x, y) for x in (3, 12) for y in (9, 10)))

    @classmethod
    def _throw(cls, s: pygame.Surface, skin: Color, sleeve: Color) -> None:
        cls._dots(s, sleeve, ((x, y) for x in (12, 13) for y in (9, 10)))
        cls._dots(s, skin, ((14, 9), (14, 10)))
        cls._dots(s, OUTLINE, ((x, y) for x in (12, 13, 14) for y in (8, 11)))
        cls._dots(s, OUTLINE, ((15, 9), (15, 10)))
        cls._dots(s, sleeve, ((3, 10), (3, 11)))
        cls._dots(s, skin, ((3, 12),))
        cls._dots(s, OUTLINE, ((2, 10), (2, 11), (2, 12), (3, 13)))

    @staticmethod
    def _dots(s: pygame.Surface, color: Color, points: Iterable[Point]) -> None:
        for point in points:
            s.set_at(point, color)
