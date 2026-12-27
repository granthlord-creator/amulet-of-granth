"""
Classes or Structs:
    HeadingPainter: Paints large two-tone titles with a dark outline.

Purpose:
    This module gives titles more weight than ordinary text.
    Large thin letters looked weak, so headings look cast in metal instead.
    Every screen title goes through here and matches the others.

Description:
    A heading is pixel text with a lighter upper half, a darker lower half and an outline.
    The outline is stamped from the letters' own mask in eight directions.
    Finished headings are cached by text, size and colour (Flyweight pattern).
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.font_book import FontBook
from aog.ui.theme.constants import BRASS_LIGHT, OUTLINE, UNIT

UPPER_ROWS = 4
CACHE_LIMIT = 64


class HeadingPainter:
    def __init__(self, fonts: FontBook) -> None:
        self._fonts = fonts
        self._cache: dict[tuple[str, int, Color], pygame.Surface] = {}

    def draw(
        self,
        screen: pygame.Surface,
        text: str,
        center_x: int,
        y: float,
        size: int = 34,
        color: Color = BRASS_LIGHT,
    ) -> pygame.Rect:
        image = self._image(text, size, color)
        return screen.blit(image, (center_x - image.get_width() // 2, y))

    def _image(self, text: str, size: int, color: Color) -> pygame.Surface:
        key = (text, size, color)
        if key not in self._cache:
            if len(self._cache) >= CACHE_LIMIT:
                self._cache.clear()
            self._cache[key] = self._paint(text, size, color)
        return self._cache[key]

    def _paint(self, text: str, size: int, color: Color) -> pygame.Surface:
        font = self._fonts.get(size)
        dot = font.scale
        letters = font.render(text, False, color)
        lower = font.render(text, False, tuple(c * 2 // 3 for c in color))
        split = UPPER_ROWS * dot
        letters.fill((0, 0, 0, 0), (0, split, letters.get_width(), letters.get_height()))
        letters.blit(lower, (0, split), (0, split, *lower.get_size()))
        ink = font.shared(text, OUTLINE)
        edge = max(UNIT, dot // 2)
        out = pygame.Surface(
            (letters.get_width() + edge * 2, letters.get_height() + edge * 3), pygame.SRCALPHA
        )
        for dx in (0, 1, 2):
            for dy in (0, 1, 2, 3):
                out.blit(ink, (dx * edge, dy * edge))
        out.blit(letters, (edge, edge))
        return out
