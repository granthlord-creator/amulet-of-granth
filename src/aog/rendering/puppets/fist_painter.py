"""
Classes or Structs:
    FistPainter: Draws arms that are stretched out to punch.

Purpose:
    The arms of a figure are only a few pixels that hang at its side.
    Moving those pixels makes a hand float in the air instead of punching.
    This module draws the whole arm from the shoulder to the fist.

Description:
    FistPainter takes its colours from the arms of the Puppet, so sleeves and gloves fit.
    Each arm is a bar with a bigger fist at its end and a dark edge around it.
    A fist that has just hit gets a few bright streaks.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import OUTLINE
from aog.rendering.puppets.constants import ARM_LEFT, ARM_RIGHT
from aog.rendering.puppets.puppet_part import PuppetPart

SPARK = (255, 246, 214)
# The left arm comes across the chest, so it starts closer to the middle.
ACROSS = 5
POPS = (((2, -3), (4, -5)), ((3, 0), (5, 0)), ((2, 3), (4, 5)))


class FistPainter:
    def __init__(self, parts: tuple[PuppetPart, ...]) -> None:
        arms = {part.name: part for part in parts if part.name in (ARM_LEFT, ARM_RIGHT)}
        self._right, self._left = arms.get(ARM_RIGHT), arms.get(ARM_LEFT)
        self.skin, self._sleeve = self._colors(self._left or self._right)

    @staticmethod
    def _colors(arm: PuppetPart | None) -> tuple[Color | None, Color | None]:
        """The hand is the lowest pixel of an arm and the sleeve the highest."""
        if arm is None:
            return None, None
        box, picture = arm.picture.get_bounding_rect(), arm.picture
        found = [
            tuple(picture.get_at((x, y))[:3])
            for y in range(box.top, box.bottom)
            for x in range(box.left, box.right)
            if picture.get_at((x, y)).a and picture.get_at((x, y))[:3] != OUTLINE
        ]
        return (found[-1], found[0]) if found else (None, None)

    def draw(
        self, board: pygame.Surface, lean: tuple[int, int, int], fists: tuple[int, int, bool]
    ) -> None:
        right, left, hit = fists
        if self._right is None or self._left is None or self.skin is None:
            return
        for arm, start, reach in (
            (self._left, ACROSS, left),
            (self._right, 0, right),
        ):
            x = round(arm.pivot[0]) + start + lean[0]
            y = round(arm.pivot[1]) + lean[1]
            fist = pygame.Rect(x + reach - 1, y - 1, 3, 3)
            sleeve = pygame.Rect(x, y, max(0, reach - 1), 2)
            for shape in (sleeve, fist):
                if shape.w:
                    board.fill(OUTLINE, shape.inflate(2, 0))
                    board.fill(OUTLINE, shape.inflate(0, 2))
            board.fill(self._sleeve, sleeve)
            board.fill(self.skin, fist)
            if hit and reach == max(right, left):
                for begin, end in POPS:
                    pygame.draw.line(
                        board,
                        SPARK,
                        (fist.centerx + begin[0], fist.centery + begin[1]),
                        (fist.centerx + end[0], fist.centery + end[1]),
                    )
