"""
Classes or Structs:
    GothicWallPainter: Draws the front of the walls in the Crypts.

Purpose:
    This module turns plain walls into an arcade of pointed arches.
    The Crypts should look like a church under the earth from the first step.
    Each stage of the Crypts gets its own filling between the same pillars.

Description:
    GothicWallPainter paints on the small pixel canvas and enlarges the result like WallPainter.
    Even looks are slim pillars and odd looks are arches, so a wall alternates between them.
    The style name decides whether an arch holds bare stone, tracery, or iron bars with velvet.
"""

from __future__ import annotations

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.core.types import Color
from aog.rendering.constants import CANVAS, OUTLINE, TILE
from aog.rendering.sprites.color_mood import cool
from aog.rendering.sprites.pixel_canvas import shade

# Half of the opening's width on each row, from the pointed tip down to the sill.
ARCH = (0, 1, 2, 3, 4, 4, 5, 5, 5, 5)
ARCH_TOP = 5
VELVET: Color = (74, 26, 40)
VELVET_LIGHT: Color = (112, 34, 50)
IRON: Color = (78, 76, 94)
CHAPEL, ROYAL = "chapel", "royal"


class GothicWallPainter:
    @classmethod
    def face(cls, biome: BiomeTemplate, look: int) -> pygame.Surface:
        s, wall = pygame.Surface((CANVAS, CANVAS)), biome.wall
        s.fill(cool(wall, 0.72))
        for y in (8, 12):
            s.fill(cool(wall, 0.52), (0, y, CANVAS, 1))
        s.fill(shade(wall, 1.18), (0, 0, CANVAS, 3))
        s.fill(shade(wall, 1.42), (0, 0, CANVAS, 1))
        s.fill(OUTLINE, (0, 3, CANVAS, 1))
        if look % 2:
            cls._arch(s, biome)
        else:
            cls._pillar(s, wall)
        s.fill(OUTLINE, (0, CANVAS - 1, CANVAS, 1))
        return pygame.transform.scale(s, (TILE, TILE))

    @staticmethod
    def _pillar(s: pygame.Surface, wall: Color) -> None:
        for x, tone in ((5, 0.62), (6, 1.1), (7, 1.26), (8, 0.98), (9, 0.76), (10, 0.5)):
            color = shade(wall, tone) if tone > 1 else cool(wall, tone)
            s.fill(color, (x, 6, 1, 8))
        for y, left, width in ((4, 3, 10), (5, 4, 8), (13, 4, 8), (14, 3, 10)):
            s.fill(shade(wall, 1.2) if y in (4, 13) else cool(wall, 0.84), (left, y, width, 1))

    @classmethod
    def _arch(cls, s: pygame.Surface, biome: BiomeTemplate) -> None:
        wall, middle = biome.wall, CANVAS // 2
        for row, half in enumerate(ARCH):
            y = ARCH_TOP + row
            s.fill(shade(wall, 1.16), (middle - half - 2, y, half * 2 + 3, 1))
            s.fill(cool(wall, 0.9), (middle + half, y, 1, 1))
        s.set_at((middle - 1, ARCH_TOP - 1), shade(wall, 1.3))
        for row, half in enumerate(ARCH):
            if half:
                y = ARCH_TOP + row
                s.fill(cool(wall, 0.3), (middle - half - 1, y, half * 2, 1))
                s.fill(cool(wall, 0.42), (middle + half - 2, y, 1, 1))
        if biome.wall_style == CHAPEL:
            cls._tracery(s, wall)
        elif biome.wall_style == ROYAL:
            cls._velvet(s)

    @staticmethod
    def _tracery(s: pygame.Surface, wall: Color) -> None:
        """A stone bar and a small ring, as in an empty church window."""
        light = cool(wall, 0.78)
        s.fill(light, (7, 9, 1, 6))
        for x, y in ((7, 6), (6, 7), (8, 7), (7, 8)):
            s.set_at((x, y), light)

    @staticmethod
    def _velvet(s: pygame.Surface) -> None:
        """A torn drape behind black iron bars."""
        for x, length in ((3, 5), (4, 6), (5, 4), (9, 3), (10, 6), (11, 4)):
            s.fill(VELVET_LIGHT if x in (4, 10) else VELVET, (x, 9, 1, min(length, 6)))
        for x in (5, 7, 9):
            s.fill(IRON, (x, 8, 1, 7))
        s.fill(IRON, (3, 11, 9, 1))
