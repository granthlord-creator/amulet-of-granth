"""
Classes or Structs:
    PixelSign: Paints a tiny drawing made of rows of dots with a dark edge.

Purpose:
    This module gives all small signs over creatures one look.
    Element marks and ailment signs share the same size and outline.
    A dark edge keeps them readable on any floor.

Description:
    PixelSign turns rows of text into a surface, where every # is a dot.
    It is scaled up without smoothing, so the dots stay sharp.
    Callers keep the result, because painting it every frame would be wasteful.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color

DOTS = 7
SCALE = 2
EDGE = (16, 12, 24)


class PixelSign:
    @staticmethod
    def paint(rows: tuple[str, ...], color: Color) -> pygame.Surface:
        dots = pygame.Surface((DOTS + 2, DOTS + 2), pygame.SRCALPHA)
        cells = ((x, y, c) for y, row in enumerate(rows) for x, c in enumerate(row))
        spots = [(x + 1, y + 1) for x, y, c in cells if c == "#"]
        for x, y in spots:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                dots.set_at((x + dx, y + dy), EDGE)
        for spot in spots:
            dots.set_at(spot, color)
        side = (DOTS + 2) * SCALE
        return pygame.transform.scale(dots, (side, side))
