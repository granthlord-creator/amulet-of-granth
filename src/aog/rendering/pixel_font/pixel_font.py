"""
Classes or Structs:
    PixelFont: The game's own pixel lettering at one whole-number scale.

Purpose:
    This module draws text with square pixels instead of smooth letters.
    A smooth font looked out of place next to the chunky sprites.
    Whole-number scales keep every dot of a letter the same size.

Description:
    PixelFont copies the size and render calls of a pygame font, so callers need no changes.
    Letter shapes are shared masks, and finished strings are kept in a cache (Flyweight pattern).
    The render method hands out copies because callers may change the transparency of the result.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.pixel_font.glyphs import GLYPH_ROWS, GLYPHS, SPACE_WIDTH

MISSING = "?"
CACHE_LIMIT = 768


class PixelFont:
    def __init__(self, scale: int) -> None:
        self.scale = scale
        self._cache: dict[tuple[str, Color], pygame.Surface] = {}

    @staticmethod
    def rows(char: str) -> list[str]:
        """The dot rows of one letter; unknown letters show as a question mark."""
        if char == " ":
            return ["." * SPACE_WIDTH]
        return GLYPHS.get(char, GLYPHS[MISSING]).split("|")

    def size(self, text: str) -> tuple[int, int]:
        dots = sum(len(self.rows(char)[0]) + 1 for char in text)
        return max(0, dots - 1) * self.scale, GLYPH_ROWS * self.scale

    def shared(self, text: str, color: Color) -> pygame.Surface:
        """The cached picture of a string; treat it as read-only."""
        key = (text, tuple(color[:3]))
        image = self._cache.get(key)
        if image is None:
            if len(self._cache) >= CACHE_LIMIT:
                self._cache.clear()
            image = self._cache[key] = self._paint(text, color)
        return image

    def render(self, text: str, antialias: bool, color: Color) -> pygame.Surface:
        """Same call as pygame.font.Font.render; antialias is ignored on purpose."""
        return self.shared(text, color).copy()

    def _paint(self, text: str, color: Color) -> pygame.Surface:
        width, _ = self.size(text)
        dots = pygame.Surface((max(1, width // self.scale), GLYPH_ROWS), pygame.SRCALPHA)
        x = 0
        for char in text:
            rows = self.rows(char)
            for y, row in enumerate(rows):
                for dx, dot in enumerate(row):
                    if dot == "#":
                        dots.set_at((x + dx, y), color)
            x += len(rows[0]) + 1
        return pygame.transform.scale_by(dots, self.scale)
