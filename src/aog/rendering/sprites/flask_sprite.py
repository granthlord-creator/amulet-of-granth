"""
Classes or Structs:
    FlaskSprite: Draws the living flask that an Alchemist's Echo is.

Purpose:
    This module gives the Alchemist's Echo a body of its own.
    The ingredients lie in the flask as layers, so its mixture can be read at a glance.
    Two short legs show that it is about to walk away.

Description:
    FlaskSprite paints a dot picture with PixelCanvas-sized dots and caches it by mixture.
    The dots of the liquid take the color of the ingredient at their height.
    It returns the picture and its white shape, like every other sprite of a creature.
"""

from __future__ import annotations

from functools import lru_cache

import pygame

from aog.core.types import Color
from aog.rendering.constants import TILE
from aog.systems.echo.constants import FLASK_COLORS

DOTS = (
    ".....bbbb.....",
    ".....bBBb.....",
    "....gggggg....",
    ".....g..g.....",
    ".....g..g.....",
    "....g....g....",
    "...gWllllLg...",
    "..gWllllllLg..",
    ".gWkkllllkklg.",
    ".gllkkllkkllg.",
    ".gllllllllllg.",
    ".gllllllllllg.",
    "..gllllllllg..",
    "...gggggggg...",
    "...k......k...",
    "..kk.....kk...",
)
INKS: dict[str, Color] = {
    "b": (138, 90, 50),
    "B": (176, 124, 76),
    "g": (176, 214, 236),
    "W": (250, 252, 255),
    "k": (40, 36, 54),
}
LIQUID = "lL"
FIRST_ROW, LAST_ROW = 6, 12


class FlaskSprite:
    @staticmethod
    @lru_cache(maxsize=64)
    def pictures(recipe: tuple[str, ...]) -> tuple[pygame.Surface, pygame.Surface]:
        """The flask and its white shape, for this mixture from the bottom to the top."""
        dot = TILE // len(DOTS)
        size = len(DOTS[0]) * dot, len(DOTS) * dot
        picture = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        shape = picture.copy()
        left, top = (TILE - size[0]) // 2, TILE - size[1]
        for y, row in enumerate(DOTS):
            for x, ink in enumerate(row):
                if ink == ".":
                    continue
                spot = pygame.Rect(left + x * dot, top + y * dot, dot, dot)
                picture.fill(FlaskSprite._color(ink, y, recipe), spot)
                shape.fill((255, 255, 255), spot)
        return picture, shape

    @staticmethod
    def _color(ink: str, row: int, recipe: tuple[str, ...]) -> Color:
        if ink not in LIQUID:
            return INKS[ink]
        height = (LAST_ROW - row) / (LAST_ROW - FIRST_ROW + 1)
        red, green, blue = FLASK_COLORS[recipe[int(height * len(recipe))]]
        glow = 40 if ink == "L" else 0
        return min(255, red + glow), min(255, green + glow), min(255, blue + glow)
