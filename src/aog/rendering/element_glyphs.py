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

from aog.rendering.pixel_sign import PixelSign
from aog.systems.elements.constants import EARTH, ELEMENT_COLORS, FIRE, FROST, LIGHTNING, WIND

GLYPHS: dict[str, tuple[str, ...]] = {
    FIRE: ("...#...", "..##...", "..###..", ".####.#", "###.###", "##...##", ".#####."),
    FROST: ("#..#..#", ".#.#.#.", "..###..", "#######", "..###..", ".#.#.#.", "#..#..#"),
    LIGHTNING: ("....##.", "...##..", "..##...", ".#####.", "...##..", "..##...", ".##...."),
    EARTH: ("...#...", "..###..", "..###..", ".##.##.", ".##.###", "###.###", "#######"),
    WIND: (".###...", "....#..", "#####..", ".......", "######.", "......#", "...###."),
}


class ElementGlyphs:
    @staticmethod
    @lru_cache(maxsize=None)
    def of(element: str) -> pygame.Surface:
        """The sign of an element on a clear background."""
        return PixelSign.paint(GLYPHS[element], ELEMENT_COLORS[element])
