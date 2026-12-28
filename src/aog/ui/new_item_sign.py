"""
Classes or Structs:
    NewItemSign: Draws the small mark that says something new is here.

Purpose:
    This module gives new items one sign that looks the same everywhere.
    Players see it on the bag button and on the item itself.
    The matching picture leads the eye from the button to the item.

Description:
    NewItemSign is a stateless painter that draws a small diamond with a dark edge.
    It stands in the upper right corner of the given rectangle.
    Stack counts and prices use the lower corners, so nothing overlaps.
"""

from __future__ import annotations

import pygame

from aog.ui.theme.constants import OUTLINE, TIME

SIZE, INSET = 6, 9


class NewItemSign:
    @staticmethod
    def draw(screen: pygame.Surface, rect: pygame.Rect) -> None:
        x, y = rect.right - INSET, rect.y + INSET
        for color, size in ((OUTLINE, SIZE + 2), (TIME, SIZE)):
            points = ((x, y - size), (x + size, y), (x, y + size), (x - size, y))
            pygame.draw.polygon(screen, color, points)
