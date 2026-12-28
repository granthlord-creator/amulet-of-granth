"""
Classes or Structs:
    RectWalker: Finds the next entry of a window in one direction.

Purpose:
    This module lets the arrow keys walk over any layout.
    Grids, columns and loose slots all work without a map of neighbours.
    A direction with nothing in it leaves the pointer where it is.

Description:
    RectWalker is a stateless helper that compares the middles of the rectangles.
    Entries straight ahead win over nearer ones off to the side.
    The first entry is chosen when nothing was chosen before.
"""

from __future__ import annotations

from collections.abc import Sequence

import pygame

SIDEWAYS = 3


class RectWalker:
    @staticmethod
    def step(
        rects: Sequence[pygame.Rect], pos: tuple[int, int] | None, direction: tuple[int, int]
    ) -> pygame.Rect | None:
        if pos is None:
            return rects[0] if rects else None
        dx, dy = direction

        def cost(rect: pygame.Rect) -> tuple[int, int]:
            x, y = rect.centerx - pos[0], rect.centery - pos[1]
            ahead, aside = x * dx + y * dy, abs(x * dy) + abs(y * dx)
            return ahead, ahead + SIDEWAYS * aside

        ahead = [rect for rect in rects if cost(rect)[0] > 0]
        return min(ahead, key=lambda rect: cost(rect)[1], default=None)
