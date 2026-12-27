"""
Classes or Structs:
    ElementGlyphs: Draws a small sign for each of the five elements.

Purpose:
    This module gives every element one tiny picture.
    The same sign stands over a marked enemy and on the button that uses the element next.
    A player who knows one of them can therefore read the other.

Description:
    The signs are seven dots wide and high and use the colour of their element.
    A dark edge keeps them readable on any floor.
    Finished pictures are cached by element (Flyweight pattern).
"""

from __future__ import annotations

from functools import lru_cache

import pygame

from aog.systems.elements.constants import EARTH, ELEMENT_COLORS, FIRE, FROST, LIGHTNING, WIND

GLYPHS: dict[str, tuple[str, ...]] = {
    FIRE: ("...#...", "..##...", "..###..", ".####.#", "###.###", "##...##", ".#####."),
    FROST: ("#..#..#", ".#.#.#.", "..###..", "#######", "..###..", ".#.#.#.", "#..#..#"),
    LIGHTNING: ("....##.", "...##..", "..##...", ".#####.", "...##..", "..##...", ".##...."),
    EARTH: ("...#...", "..###..", "..###..", ".##.##.", ".##.###", "###.###", "#######"),
    WIND: (".###...", "....#..", "#####..", ".......", "######.", "......#", "...###."),
}
DOTS = 7
SCALE = 2
EDGE = (16, 12, 24)


class ElementGlyphs:
    @staticmethod
    @lru_cache(maxsize=None)
    def of(element: str) -> pygame.Surface:
        """The sign of an element on a clear background."""
        dots = pygame.Surface((DOTS + 2, DOTS + 2), pygame.SRCALPHA)
        cells = ((x, y, c) for y, row in enumerate(GLYPHS[element]) for x, c in enumerate(row))
        spots = [(x + 1, y + 1) for x, y, c in cells if c == "#"]
        for x, y in spots:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                dots.set_at((x + dx, y + dy), EDGE)
        for spot in spots:
            dots.set_at(spot, ELEMENT_COLORS[element])
        side = (DOTS + 2) * SCALE
        return pygame.transform.scale(dots, (side, side))
