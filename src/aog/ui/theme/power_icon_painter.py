"""
Classes or Structs:
    PowerIconPainter: Paints the full-colour pictures of abilities and spells.

Purpose:
    This module turns the drawings of the PowerIconBook into pictures at any size.
    The hotbar, the spellbook and the character screen all show the same picture.
    A power that can't be used right now turns grey but keeps its shape.

Description:
    PowerIconPainter fills one dot per letter and puts a dark outline around the shape.
    Finished pictures are cached by power, size and state (Flyweight pattern).
    It runs on the main thread only, like everything that draws.
"""

from __future__ import annotations

import pygame

from aog.ui.theme.constants import OUTLINE, UNIT
from aog.ui.theme.power_icon_book import POWER_DOTS, PowerIconBook

POWER_ICON_DOTS = POWER_DOTS + 2
SPENT = (104, 104, 124)


class PowerIconPainter:
    def __init__(self, book: PowerIconBook | None = None) -> None:
        self.book = book if book is not None else PowerIconBook()
        self._cache: dict[tuple[str, int, bool], pygame.Surface] = {}

    def icon(self, key: str, scale: int = UNIT, usable: bool = True) -> pygame.Surface:
        place = (key, scale, usable)
        if place not in self._cache:
            art = self._paint(key)
            if not usable:
                art = pygame.transform.grayscale(art)
                art.fill(SPENT, special_flags=pygame.BLEND_RGB_MULT)
            self._cache[place] = pygame.transform.scale_by(art, scale)
        return self._cache[place]

    def _paint(self, key: str) -> pygame.Surface:
        size = (POWER_ICON_DOTS, POWER_ICON_DOTS)
        dots = pygame.Surface(size, pygame.SRCALPHA)
        for y, row in enumerate(self.book.rows(key)):
            for x, ink in enumerate(row):
                if ink in self.book.inks:
                    dots.set_at((x + 1, y + 1), self.book.inks[ink])
        shape = pygame.mask.from_surface(dots).to_surface(
            setcolor=OUTLINE, unsetcolor=(0, 0, 0, 0)
        )
        out = pygame.Surface(size, pygame.SRCALPHA)
        for offset in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            out.blit(shape, offset)
        out.blit(dots, (0, 0))
        return out
