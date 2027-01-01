"""
Classes or Structs:
    ThemedWallPainter: Draws the front of a wall in the material of its theme.

Purpose:
    This module joins the wall materials of the Dungeon and the Crypts.
    The tile painter only has to ask whether a style is known here.
    A new material needs one function and one line in its table.

Description:
    ThemedWallPainter is a Facade over the two tables of wall pattern Strategies.
    Every pattern starts from the same frame, so all walls keep their height and lit rim.
    The result is enlarged once, like every other tile.
"""

from __future__ import annotations

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.rendering.constants import CANVAS, OUTLINE, TILE
from aog.rendering.sprites.crypt_wall_patterns import CRYPT_WALL_PATTERNS
from aog.rendering.sprites.temple_patterns import temple
from aog.rendering.sprites.wall_patterns import FOOT, WALL_PATTERNS, frame

PATTERNS = {**WALL_PATTERNS, **CRYPT_WALL_PATTERNS, "temple": temple}


class ThemedWallPainter:
    @staticmethod
    def knows(style: str) -> bool:
        return style in PATTERNS

    @staticmethod
    def face(biome: BiomeTemplate, look: int) -> pygame.Surface:
        s = frame(biome)
        PATTERNS[biome.wall_style](s, biome, look)
        s.fill(OUTLINE, (0, FOOT, CANVAS, 1))
        return pygame.transform.scale(s, (TILE, TILE))
