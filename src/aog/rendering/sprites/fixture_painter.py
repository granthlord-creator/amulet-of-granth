"""
Classes or Structs:
    FixturePainter: Paints pillars, dead trees, crystals and stairs.

Purpose:
    Large objects break up the floor and tell the areas apart.
    They share the outline and the shading of the creatures, so nothing looks pasted in.
    Stairs glow a little, because the player always looks for them.

Description:
    FixturePainter returns see-through pictures for obstacles and whole tiles for stairs.
    Obstacle picks the drawing by the biome's obstacle style.
    The colours come from the biome, except for bark, leaves and crystal.
"""

from __future__ import annotations

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.core.types import Color
from aog.rendering.constants import OUTLINE, TILE
from aog.rendering.sprites.color_mood import cool, mixed
from aog.rendering.sprites.fixture_shapes import FIXTURE_SHAPES
from aog.rendering.sprites.floor_painter import FloorPainter
from aog.rendering.sprites.pixel_canvas import canvas, finish, shade

STEPS = 4
BARK: Color = (92, 66, 54)
LEAF: Color = (64, 92, 58)
CRYSTAL: Color = (104, 172, 214)
UP_GLOW: Color = (120, 190, 220)
DOWN_GLOW: Color = (206, 156, 84)
Box = tuple[int, int, int, int]


class FixturePainter:
    @classmethod
    def obstacle(cls, biome: BiomeTemplate) -> pygame.Surface:
        s = canvas()
        if biome.obstacle == "tree":
            cls._tree(s)
        elif biome.obstacle == "crystal":
            cls._crystal(s)
        elif biome.obstacle in FIXTURE_SHAPES:
            FIXTURE_SHAPES[biome.obstacle](s, biome.wall)
        elif biome.obstacle == "column":
            cls._column(s, biome.wall)
        else:
            cls._pillar(s, biome.wall)
        return finish(s)

    @staticmethod
    def _boxes(s: pygame.Surface, boxes: tuple[tuple[Color, Box], ...]) -> None:
        for color, box in boxes:
            s.fill(color, box)

    @classmethod
    def _pillar(cls, s: pygame.Surface, stone: Color) -> None:
        cls._boxes(
            s,
            (
                (cool(stone, 0.95), (5, 4, 6, 9)),
                (shade(stone, 1.35), (5, 4, 2, 9)),
                (cool(stone, 0.68), (9, 4, 2, 9)),
                (shade(stone, 1.2), (3, 1, 10, 3)),
                (shade(stone, 1.55), (3, 1, 10, 1)),
                (shade(stone, 1.1), (3, 12, 10, 2)),
                (cool(stone, 0.7), (3, 14, 10, 1)),
                (OUTLINE, (9, 6, 1, 1)),
                (OUTLINE, (8, 7, 1, 1)),
            ),
        )

    @classmethod
    def _column(cls, s: pygame.Surface, stone: Color) -> None:
        """A bundle of slim shafts, as in a cathedral."""
        shafts = ((3, 1.0), (5, 1.3), (7, 1.12), (9, 0.86), (11, 0.62))
        for x, tone in shafts:
            light = shade(stone, tone) if tone > 1 else cool(stone, tone)
            s.fill(light, (x, 3, 2, 10))
            s.fill(cool(stone, max(0.5, tone - 0.42)), (x + 1, 3, 1, 10))
        cls._boxes(
            s,
            (
                (shade(stone, 1.25), (2, 1, 12, 2)),
                (shade(stone, 1.55), (2, 1, 12, 1)),
                (cool(stone, 0.7), (3, 3, 10, 1)),
                (shade(stone, 1.1), (2, 12, 12, 2)),
                (cool(stone, 0.7), (2, 14, 12, 1)),
            ),
        )

    @classmethod
    def _tree(cls, s: pygame.Surface) -> None:
        dark, light = cool(LEAF, 0.68), shade(LEAF, 1.35)
        cls._boxes(
            s,
            (
                (BARK, (7, 9, 3, 6)),
                (cool(BARK, 0.7), (9, 9, 1, 6)),
                (cool(BARK, 0.8), (5, 14, 6, 1)),
                (dark, (2, 4, 12, 6)),
                (dark, (4, 2, 8, 9)),
                (LEAF, (3, 3, 9, 5)),
                (LEAF, (5, 1, 6, 6)),
                (light, (5, 2, 4, 1)),
                (light, (4, 4, 2, 1)),
                (light, (9, 5, 2, 1)),
                (dark, (7, 6, 2, 1)),
            ),
        )

    @staticmethod
    def _crystal(s: pygame.Surface) -> None:
        dark, light = cool(CRYSTAL, 0.55), mixed(CRYSTAL, (255, 255, 255), 0.65)
        pygame.draw.polygon(s, CRYSTAL, [(8, 1), (11, 5), (10, 14), (6, 14), (5, 5)])
        pygame.draw.polygon(s, dark, [(9, 3), (11, 5), (10, 14), (9, 14)])
        pygame.draw.line(s, light, (7, 3), (6, 12))
        pygame.draw.polygon(s, CRYSTAL, [(12, 8), (14, 10), (13, 14), (11, 14)])
        pygame.draw.line(s, dark, (13, 10), (13, 14))
        pygame.draw.polygon(s, CRYSTAL, [(3, 9), (4, 11), (4, 14), (2, 14), (2, 11)])
        s.set_at((3, 10), light)

    @staticmethod
    def stairs(biome: BiomeTemplate, down: bool) -> pygame.Surface:
        s, wall = FloorPainter.ground(biome, 0), biome.wall
        s.fill(OUTLINE, (1, 1, 14, 14))
        s.fill(mixed(shade(wall, 1.1), DOWN_GLOW if down else UP_GLOW, 0.4), (2, 2, 12, 12))
        for i in range(STEPS):
            tone = 1.05 - 0.24 * i if down else 0.45 + 0.24 * i
            y = 2 + i * 3
            s.fill(cool(wall, tone) if tone <= 1 else shade(wall, tone), (3, y, 10, 3))
            s.fill(shade(wall, tone * 1.25), (3, y, 10, 1))
            if down:
                s.fill(OUTLINE, (3, y + 2, 10, 1))
        return pygame.transform.scale(s, (TILE, TILE))
