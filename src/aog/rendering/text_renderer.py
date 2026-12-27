"""
Classes or Structs:
    TextRenderer: Draws shadowed pixel text onto a surface.

Purpose:
    This module gives every screen the same readable text style.
    Text gets a black shadow so it stays readable over the map.
    Centring and line wrapping are handled here so panels never overflow.

Description:
    TextRenderer wraps the shared FontBook injected through its constructor.
    The draw method blits the cached shadow first and the cached coloured text on top.
    It returns the text width so callers can lay out rows, and wrap splits long text by words.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import SHADOW, WHITE
from aog.rendering.font_book import FontBook

SHADOW_OFFSET = 2


class TextRenderer:
    def __init__(self, fonts: FontBook) -> None:
        self.fonts = fonts

    def draw(
        self,
        surface: pygame.Surface,
        text: str,
        pos: tuple[float, float],
        color: Color = WHITE,
        size: int = 22,
        center: bool = False,
        shadow: bool = True,
        right: bool = False,
    ) -> int:
        font = self.fonts.get(size)
        image = font.shared(text, color)
        x, y = pos
        if center:
            x -= image.get_width() // 2
        elif right:
            x -= image.get_width()
        if shadow:
            surface.blit(font.shared(text, SHADOW), (x + SHADOW_OFFSET, y + SHADOW_OFFSET))
        surface.blit(image, (x, y))
        return image.get_width()

    def wrap(self, text: str, width: int, size: int = 22) -> list[str]:
        """Split text between words into lines no wider than width, keeping any indent."""
        lines: list[str] = []
        body = text.lstrip(" ")
        indent = text[: len(text) - len(body)]
        line = ""
        for word in body.split(" "):
            longer = f"{line} {word}" if line else indent + word
            if line and self.fonts.width(longer, size) > width:
                lines.append(line)
                line = indent + word
            else:
                line = longer
        lines.append(line)
        return lines
