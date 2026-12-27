"""
Classes or Structs:
    ConsumableIconPainter: Paints scroll and potion icons by their run-specific look.

Purpose:
    This module draws consumables the way the player sees them this run.
    An unidentified potion shows its liquid colour and a scroll shows its seal colour.
    Identifying an item does not change its icon, so you learn to recognise them.

Description:
    ConsumableIconPainter reads the potion looks and seal colours from the injected content.
    Scrolls are parchment with text lines and a seal coloured by the last digit of the look index.
    Potions are glass flasks filled with the look's liquid colour.
"""

from __future__ import annotations

import pygame

from aog.content.content_registry import ContentRegistry
from aog.rendering.sprites.pixel_canvas import canvas


class ConsumableIconPainter:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def paint(self, kind: str, look: int) -> pygame.Surface:
        return self._scroll(look) if kind == "scroll" else self._potion(look)

    def potion_color(self, look: int) -> tuple[int, int, int]:
        return self._content.appearances.potion_looks[look].color

    def _scroll(self, look: int) -> pygame.Surface:
        s = canvas()
        pygame.draw.rect(s, (225, 210, 170), (3, 3, 10, 10))
        pygame.draw.rect(s, (195, 175, 130), (2, 2, 12, 2))
        pygame.draw.rect(s, (195, 175, 130), (2, 12, 12, 2))
        for y in (6, 8, 10):
            pygame.draw.line(s, (120, 100, 80), (5, y), (11 - (y % 3), y))
        seals = self._content.appearances.seal_colors
        pygame.draw.circle(s, seals[look % len(seals)], (11, 11), 2)
        return s

    def _potion(self, look: int) -> pygame.Surface:
        s = canvas()
        glass = (200, 220, 230)
        pygame.draw.rect(s, (140, 100, 60), (6, 1, 4, 2))
        pygame.draw.rect(s, glass, (6, 3, 4, 3))
        pygame.draw.circle(s, glass, (8, 10), 5)
        pygame.draw.circle(s, self.potion_color(look), (8, 10), 4)
        pygame.draw.rect(s, glass, (5, 6, 6, 2))
        s.set_at((6, 8), (255, 255, 255))
        return s
