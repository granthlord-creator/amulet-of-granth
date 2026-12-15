"""
Classes or Structs:
    Tooltip: Draws a boxed list of coloured lines near the mouse.

Purpose:
    This module shows details about whatever the mouse is over.
    Items, monsters and inventory cells all use the same box style.
    The box is pushed back on screen when it would spill off an edge.

Description:
    Tooltip measures the widest line with the shared FontBook to size its box.
    Lines are tuples of text and colour drawn one under another.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.font_book import FontBook
from aog.ui.constants import LINE_HEIGHT, PANEL_BORDER, PANEL_FILL

Line = tuple[str, Color]


class Tooltip:
    def __init__(self, fonts: FontBook) -> None:
        self._fonts = fonts

    def draw(self, screen: pygame.Surface, lines: list[Line], pos: tuple[int, int]) -> None:
        font = self._fonts.get(22)
        w = max(font.size(text)[0] for text, _ in lines) + 20
        h = len(lines) * LINE_HEIGHT + 14
        x = min(pos[0], screen.get_width() - w - 6)
        y = min(pos[1], screen.get_height() - h - 6)
        pygame.draw.rect(screen, (0, 0, 0), (x - 2, y - 2, w + 4, h + 4))
        pygame.draw.rect(screen, PANEL_FILL, (x, y, w, h))
        pygame.draw.rect(screen, PANEL_BORDER, (x, y, w, h), 1)
        for i, (text, color) in enumerate(lines):
            screen.blit(font.render(text, True, color), (x + 10, y + 7 + i * LINE_HEIGHT))
