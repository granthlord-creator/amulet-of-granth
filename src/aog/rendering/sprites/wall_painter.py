"""
Classes or Structs:
    WallPainter: Paints walls that know which sides are open.

Purpose:
    A wall seen from the front shows its bricks, and one seen from above shows its dark top.
    Drawing the two apart gives the flat map some height.
    Lit rims mark where the stone ends and the floor begins.

Description:
    WallPainter draws on sixteen art pixels and enlarges the result once.
    Face is used when the tile to the south is open, and top for every other wall.
    The open sides are passed as letters, so that equal walls share one picture.
"""

from __future__ import annotations

import random

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.rendering.constants import CANVAS, OUTLINE, TILE
from aog.rendering.sprites.color_mood import cool
from aog.rendering.sprites.pixel_canvas import shade

BRICK_ROWS = (4, 8, 12)
BRICK_WIDTH = 8
BRICK_TONES = (0.74, 0.80, 0.86)


class WallPainter:
    @staticmethod
    def face(biome: BiomeTemplate, variant: int) -> pygame.Surface:
        wall, rng = biome.wall, random.Random(variant + 5)
        s = pygame.Surface((CANVAS, CANVAS))
        s.fill(cool(wall, 0.42))
        s.fill(shade(wall, 1.18), (0, 0, CANVAS, 3))
        s.fill(shade(wall, 1.42), (0, 0, CANVAS, 1))
        s.fill(OUTLINE, (0, 3, CANVAS, 1))
        for row, y in enumerate(BRICK_ROWS):
            shift = 0 if (row + variant) % 2 else -BRICK_WIDTH // 2
            for x in range(shift, CANVAS, BRICK_WIDTH):
                tone = rng.choice(BRICK_TONES)
                s.fill(cool(wall, tone), (x, y, BRICK_WIDTH - 1, 3))
                s.fill(cool(wall, tone + 0.16), (x, y, BRICK_WIDTH - 1, 1))
        s.fill(OUTLINE, (0, CANVAS - 1, CANVAS, 1))
        return pygame.transform.scale(s, (TILE, TILE))

    @staticmethod
    def top(biome: BiomeTemplate, open_sides: str) -> pygame.Surface:
        """The wall from above; open_sides holds the letters n, e and w."""
        wall, last = biome.wall, CANVAS - 1
        s = pygame.Surface((CANVAS, CANVAS))
        s.fill(cool(wall, 0.46))
        inner = cool(wall, 0.55)
        if "e" in open_sides:
            s.fill(wall, (12, 0, 3, CANVAS))
            s.fill(OUTLINE, (last, 0, 1, CANVAS))
            s.fill(inner, (12, 0, 1, CANVAS))
        if "w" in open_sides:
            s.fill(wall, (1, 0, 3, CANVAS))
            s.fill(OUTLINE, (0, 0, 1, CANVAS))
            s.fill(inner, (3, 0, 1, CANVAS))
        if "n" in open_sides:
            s.fill(wall, (0, 1, CANVAS, 3))
            s.fill(OUTLINE, (0, 0, CANVAS, 1))
            s.fill(inner, (0, 3, CANVAS, 1))
        return pygame.transform.scale(s, (TILE, TILE))
