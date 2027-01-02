"""
Classes or Structs:
    BowString: The string of a drawn bow, which can be pulled back and let go.

Purpose:
    The string of a bow is only a line of pixels in its picture.
    An archer looks wooden unless that line bends with the hand that pulls it.
    This module takes the line out of the picture and draws it in any state.

Description:
    BowString is a small Decorator for the hand part of a Puppet.
    It finds the string by its colour, and every point turns along with the bow.
    An arrow on the string and the sparks of its release are drawn as well.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import OUTLINE
from aog.rendering.puppets.puppet_part import PuppetPart

STRINGS: tuple[Color, ...] = ((206, 200, 186), (214, 204, 176), (200, 196, 206))
SHORTEST = 4
SHAFT, TIP, SPARK = (158, 112, 70), (226, 230, 238), (255, 246, 214)
ARROW = 9
# Short streaks that fly off in front of the bow, from and to (right, down) of the grip.
POPS = (((6, -4), (8, -6)), ((7, 0), (10, 0)), ((6, 4), (8, 6)))
FIST = ((0, 0), (1, 0), (0, 1), (1, 1))


class BowString:
    def __init__(self, hand: PuppetPart, color: Color, top: int, bottom: int, x: int) -> None:
        self._pivot, self._color = pygame.Vector2(hand.pivot), color
        self._top, self._bottom = pygame.Vector2(x, top), pygame.Vector2(x, bottom)
        self._nock = pygame.Vector2(x, (top + bottom) // 2)
        self.bow = self._without(hand, color, x)

    @classmethod
    def of(cls, hand: PuppetPart | None) -> BowString | None:
        """The string in this picture, or nothing when the hand holds no bow."""
        if hand is None:
            return None
        box, picture = hand.picture.get_bounding_rect(), hand.picture
        for color in STRINGS:
            for x in range(box.left, box.right):
                spots = [
                    y for y in range(box.top, box.bottom) if picture.get_at((x, y)) == (*color, 255)
                ]
                if len(spots) >= SHORTEST:
                    return cls(hand, color, spots[0], spots[-1], x)
        return None

    @staticmethod
    def _without(hand: PuppetPart, color: Color, x: int) -> PuppetPart:
        picture = hand.picture.copy()
        for y in range(picture.get_height()):
            if picture.get_at((x, y)) == (*color, 255):
                picture.set_at((x, y), (0, 0, 0, 0))
        # An arrow that is part of the drawing reaches past the string towards the archer.
        picture.fill((0, 0, 0, 0), pygame.Rect(0, 0, x, picture.get_height()))
        return PuppetPart(hand.name, picture, hand.pivot, hand.reach, hand.bare)

    def draw(
        self,
        board: pygame.Surface,
        move: tuple[int, int, int],
        string: tuple[int, bool, bool],
        fist: Color | None,
    ) -> None:
        pull, loaded, popping = string

        def spot(point: pygame.Vector2, right: float = 0, down: float = 0) -> tuple[int, int]:
            arm = (point + (right, down) - self._pivot).rotate(move[2])
            return round(self._pivot.x + arm.x + move[0]), round(self._pivot.y + arm.y + move[1])

        nock = spot(self._nock, -pull)
        if loaded:
            end = spot(self._nock, ARROW - pull)
            pygame.draw.line(board, OUTLINE, (nock[0], nock[1] + 1), (end[0], end[1] + 1))
            pygame.draw.line(board, OUTLINE, (nock[0], nock[1] - 1), (end[0], end[1] - 1))
        for tip in (self._top, self._bottom):
            pygame.draw.line(board, self._color, spot(tip), nock)
        if loaded:
            pygame.draw.line(board, SHAFT, nock, end)
            pygame.draw.line(board, TIP, spot(self._nock, ARROW - pull - 1), end)
        if fist is not None and pull > 0:
            for dx, dy in FIST:
                board.set_at((nock[0] - dx, nock[1] + dy), fist)
        if popping:
            for start, end in POPS:
                pygame.draw.line(
                    board, SPARK, spot(self._nock, *start), spot(self._nock, *end)
                )
