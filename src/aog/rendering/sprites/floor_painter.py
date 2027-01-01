"""
Classes or Structs:
    FloorPainter: Paints the ground of a biome in its colours and its pattern.

Purpose:
    Floors fill most of the screen, so they must stay quiet.
    Each variant shows only some of its seams, which hides the grid of tiles.
    Colours come from the biome, so every area keeps its own mood.

Description:
    FloorPainter draws on sixteen art pixels and enlarges the result once.
    It draws flagstones itself and leaves other floor styles to a pattern Strategy.
    The pick method chooses a look from the tile's place, so a floor always looks the same.
"""

from __future__ import annotations

import random

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.core.types import Color
from aog.rendering.constants import CANVAS, TILE
from aog.rendering.sprites.color_mood import cool
from aog.rendering.sprites.floor_patterns import FLOOR_PATTERNS, FloorSpot
from aog.rendering.sprites.pixel_canvas import shade
from aog.rendering.sprites.temple_patterns import marble

PATTERNS = {**FLOOR_PATTERNS, "marble": marble}
VARIANTS = 6
TONES = (1, 0.96, 1.04, 0.98, 1.02, 0.94)
SCATTER = (0, 4, 1, 0, 2, 4, 3, 0, 4, 2, 0, 5, 1, 4, 0, 3)
Line = tuple[tuple[int, int], tuple[int, int]]
# The seams and the lit edges of each variant.
SEAMS: tuple[tuple[Line, ...], ...] = (
    (((0, 15), (10, 15)), ((15, 3), (15, 15))),
    (((0, 15), (15, 15)), ((7, 0), (7, 15))),
    (((0, 8), (15, 8)), ((11, 9), (11, 15)), ((4, 0), (4, 7))),
    (((15, 0), (15, 15)), ((0, 11), (14, 11))),
    (((4, 15), (15, 15)),),
    (((0, 15), (15, 15)),),
)
EDGES: tuple[tuple[Line, ...], ...] = (
    (),
    (((8, 0), (12, 0)),),
    (((5, 0), (9, 0)),),
    (((1, 12), (6, 12)),),
    (),
    (),
)
CRACKED = 5
CRACK = ((3, 2), (6, 5), (6, 8), (10, 11))


class FloorPainter:
    @staticmethod
    def pick(x: int, y: int) -> int:
        """One of six variants, and whether the column and the row are odd."""
        variant = SCATTER[(x * 73856093 ^ y * 19349663) % len(SCATTER)]
        return variant + VARIANTS * (x % 2) + 2 * VARIANTS * (y % 2)

    @classmethod
    def paint(cls, biome: BiomeTemplate, variant: int) -> pygame.Surface:
        return pygame.transform.scale(cls.ground(biome, variant), (TILE, TILE))

    @classmethod
    def ground(cls, biome: BiomeTemplate, look: int) -> pygame.Surface:
        """The small picture of one tile before it is enlarged."""
        pattern = PATTERNS.get(biome.floor_style)
        if pattern is None:
            return cls.art(biome.floor, look)
        variant, side = look % VARIANTS, look // VARIANTS
        s = pygame.Surface((CANVAS, CANVAS))
        s.fill(biome.floor)
        pattern(s, biome.floor, FloorSpot(variant, bool(side % 2), bool(side // 2 % 2)))
        return s

    @staticmethod
    def art(color: Color, variant: int) -> pygame.Surface:
        look = variant % VARIANTS
        rng = random.Random(look * 7 + 3)
        s = pygame.Surface((CANVAS, CANVAS))
        s.fill(shade(color, TONES[look]))
        for start, end in SEAMS[look]:
            pygame.draw.line(s, cool(color, 0.82), start, end)
        for start, end in EDGES[look]:
            pygame.draw.line(s, shade(color, 1.09), start, end)
        if look == CRACKED:
            pygame.draw.lines(s, cool(color, 0.68), False, CRACK)
        for _ in range(2):
            s.set_at((rng.randrange(1, 14), rng.randrange(1, 14)), cool(color, 0.82))
        return s
