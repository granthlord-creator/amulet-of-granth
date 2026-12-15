"""
Classes or Structs:
    TextRenderer: Draws shadowed text onto a surface.

Purpose:
    This module gives every screen the same readable text style.
    Text gets a soft black shadow so it stays readable over the map.
    Centred text is handled here so callers only pass a position.

Description:
    TextRenderer wraps the shared FontBook injected through its constructor.
    The draw method renders the shadow first and the coloured text on top.
    It returns the text width so callers can lay out rows of labels.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import SHADOW, WHITE
from aog.rendering.font_book import FontBook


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
    ) -> int:
        font = self.fonts.get(size)
        image = font.render(text, True, color)
        x, y = pos
        if center:
            x -= image.get_width() // 2
        if shadow:
            surface.blit(font.render(text, True, SHADOW), (x + 2, y + 2))
        surface.blit(image, (x, y))
        return image.get_width()
