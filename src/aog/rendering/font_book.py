"""
Classes or Structs:
    FontBook: Cache of pygame fonts by point size.

Purpose:
    This module makes sure each font size is loaded only once.
    Every panel, overlay and floating number draws text in several sizes.
    Loading a font is slow, so sharing them keeps frames smooth.

Description:
    FontBook implements the Flyweight pattern with a dictionary keyed by size.
    It preloads the common sizes and creates any other size on first use.
    It uses pygame's default font and must only be used on the main thread.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import FONT_SIZES


class FontBook:
    def __init__(self) -> None:
        self._fonts: dict[int, pygame.font.Font] = {
            size: pygame.font.Font(None, size) for size in FONT_SIZES
        }

    def get(self, size: int) -> pygame.font.Font:
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(None, size)
        return self._fonts[size]

    def width(self, text: str, size: int) -> int:
        return self.get(size).size(text)[0]
