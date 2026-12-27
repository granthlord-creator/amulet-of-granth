"""
Classes or Structs:
    WindowPainter: Draws the stained glass windows of the chapels.

Purpose:
    This module shows the same queen in every window of the chapels.
    Somebody has scratched her face out of each one, and the game never says who.
    The glass is also the light of the chapels, so it must read well in the dark.

Description:
    WindowPainter turns a small letter grid into one pixel-art picture of a pointed window.
    The picture is drawn at half size and enlarged, like every other tile.
    FixtureRenderer draws it on the wall and again after the light, so the glass stays bright.
"""

from __future__ import annotations

from functools import cache

import pygame

from aog.core.types import Color

LEAD: Color = (18, 16, 30)
GLASS: dict[str, Color] = {
    "b": (70, 112, 190),
    "B": (118, 170, 232),
    "g": (232, 196, 104),
    "r": (168, 40, 58),
    "R": (214, 74, 84),
    "s": (238, 240, 250),
    "v": (92, 70, 150),
    "#": LEAD,
}
WINDOW = (
    ".....##.....",
    "....#BB#....",
    "...#bggb#...",
    "..#bgggg#b#.",
    "..#b#s##bb#.",
    ".#Bb##s#bBb#",
    ".#bb#s##bbb#",
    ".#v#rRRr#vb#",
    ".#vrrRRrrvb#",
    ".#b#rRRr#bb#",
    ".#brrRRrrbB#",
    ".#vrrRRrrvb#",
    ".###########",
)


class WindowPainter:
    @staticmethod
    @cache
    def picture() -> pygame.Surface:
        s = pygame.Surface((len(WINDOW[0]), len(WINDOW)), pygame.SRCALPHA)
        for y, row in enumerate(WINDOW):
            for x, cell in enumerate(row):
                if cell != ".":
                    s.set_at((x, y), GLASS[cell])
        return pygame.transform.scale_by(s, 2)
