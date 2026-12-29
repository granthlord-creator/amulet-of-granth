"""
Classes or Structs:
    CueBubble: Draws a small bubble with keys and a few words that points at something.

Purpose:
    This module shows a new player what to do, right where it has to be done.
    The bubble moves a little, so it is noticed without stopping the game.
    It never hides the thing it points at, and it keeps clear of the panels.

Description:
    CueBubble tries the four sides of the target and takes the first one with free room.
    Without free room it stays above or below the target and is pushed back onto the screen.
    Keys are drawn by the shared KeyCapPainter, so they look the same everywhere.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.cue import Cue
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, OUTLINE

HEIGHT = 40
PADDING = 12
KEY_GAP = 4
TEXT_SIZE = 22
ARROW = 10
BOB, BOB_SPEED = 3, 5.0
SCREEN = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT).inflate(-12, -12)
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
SIDES = (UP, DOWN, LEFT, RIGHT)


class CueBubble:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def size(self, cue: Cue) -> tuple[int, int]:
        width = self._theme.text.fonts.width(cue.text, TEXT_SIZE) + PADDING * 2
        if cue.keys:
            caps = [self._theme.keys.width(key, cue.shifted) + KEY_GAP for key in cue.keys]
            width += sum(caps) + KEY_GAP
        return (width + 1) // 2 * 2, HEIGHT

    @staticmethod
    def _beside(
        target: pygame.Rect, size: tuple[int, int], side: tuple[int, int]
    ) -> pygame.Rect:
        dx, dy = side
        reach = ARROW + BOB
        plate = pygame.Rect(0, 0, *size)
        plate.center = (
            target.centerx + dx * (target.w // 2 + reach + plate.w // 2),
            target.centery + dy * (target.h // 2 + reach + plate.h // 2),
        )
        return plate

    @classmethod
    def place(
        cls, target: pygame.Rect, size: tuple[int, int], taken: Sequence[pygame.Rect]
    ) -> tuple[pygame.Rect, tuple[int, int]]:
        """The bubble's place and the side of the target it stands on."""
        for side in SIDES:
            plate = cls._beside(target, size, side)
            if SCREEN.contains(plate) and plate.collidelist(taken) < 0:
                return plate, side
        side = UP if target.centery > SCREEN.centery else DOWN
        return cls._beside(target, size, side).clamp(SCREEN), side

    def draw(
        self,
        screen: pygame.Surface,
        cue: Cue,
        target: pygame.Rect,
        taken: Sequence[pygame.Rect],
        clock: float,
    ) -> pygame.Rect:
        """Draw the bubble and return its place, so the next one can avoid it."""
        plate, (dx, dy) = self.place(target, self.size(cue), taken)
        bob = round(math.sin(clock * BOB_SPEED) * BOB)
        shown = plate.move(dx * bob, dy * bob)
        self._theme.frames.plate(screen, shown)
        self._draw_arrow(screen, shown, target, (dx, dy))
        x = shown.x + PADDING
        for key in cue.keys:
            x += self._theme.keys.draw(screen, key, (x, shown.y + 8), cue.shifted) + KEY_GAP
        if cue.keys:
            x += KEY_GAP
        self._theme.text.draw(screen, cue.text, (x, shown.y + 13), BODY)
        return plate

    @staticmethod
    def _draw_arrow(
        screen: pygame.Surface, plate: pygame.Rect, target: pygame.Rect, side: tuple[int, int]
    ) -> None:
        """A small triangle on the edge that faces the target."""
        dx, dy = side
        if dy:
            x = max(plate.left + ARROW * 2, min(plate.right - ARROW * 2, target.centerx))
            edge = plate.bottom - 2 if dy < 0 else plate.top + 1
            base = ((x - ARROW, edge), (x + ARROW, edge))
            tip = (x, edge - dy * ARROW)
        else:
            y, edge = plate.centery, plate.right - 2 if dx < 0 else plate.left + 1
            base = ((edge, y - ARROW), (edge, y + ARROW))
            tip = (edge - dx * ARROW, y)
        pygame.draw.polygon(screen, BRASS_LIGHT, (*base, tip))
        pygame.draw.lines(screen, OUTLINE, False, (base[0], tip, base[1]), 2)
