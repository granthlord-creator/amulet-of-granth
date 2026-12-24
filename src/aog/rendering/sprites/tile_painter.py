"""
Classes or Structs:
    TilePainter: Paints floor, wall, obstacle and stair tiles for a biome.

Purpose:
    This module gives each biome its own colours and obstacle style.
    Variants add speckles and brick offsets so large areas do not look tiled.
    Stairs down and up are drawn clearly different so they are easy to find.

Description:
    TilePainter reads biome colours from the injected ContentRegistry.
    Each tile is painted from a private random stream seeded by biome and variant, so it is stable.
    Obstacles are pixel-art pillars, trees or crystals painted over a floor tile.
"""

from __future__ import annotations

import random

import pygame

from aog.content.content_registry import ContentRegistry
from aog.rendering.constants import TILE
from aog.rendering.sprites.pixel_canvas import canvas, finish, shade


class TilePainter:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def floor(self, biome_index: int, variant: int) -> pygame.Surface:
        biome = self._content.biomes[biome_index]
        rng = random.Random(biome_index * 100 + variant)
        s = pygame.Surface((TILE, TILE))
        s.fill(biome.floor)
        for _ in range(10):
            x, y = rng.randrange(0, TILE, 2), rng.randrange(0, TILE, 2)
            s.fill(shade(biome.floor, rng.choice((0.8, 0.88, 1.12))), (x, y, 2, 2))
        if variant == 0:
            x, y = rng.randrange(4, TILE - 8, 2), rng.randrange(4, TILE - 8, 2)
            s.fill(shade(biome.floor, 0.75), (x, y, 4, 2))
        return s

    def wall(self, biome_index: int, variant: int) -> pygame.Surface:
        wall = self._content.biomes[biome_index].wall
        s = pygame.Surface((TILE, TILE))
        s.fill(shade(wall, 0.7))
        s.fill(wall, (0, 0, TILE, TILE - 8))
        dark = shade(wall, 0.55)
        for row, y in enumerate(range(0, TILE - 8, 8)):
            pygame.draw.line(s, dark, (0, y), (TILE, y), 2)
            offset = (row + variant) % 2 * 8
            for x in range(offset, TILE, 16):
                pygame.draw.line(s, dark, (x, y), (x, y + 8), 2)
        pygame.draw.line(s, shade(wall, 1.25), (0, 0), (TILE, 0), 2)
        return s

    def obstacle(self, biome_index: int, variant: int) -> pygame.Surface:
        style = self._content.biomes[biome_index].obstacle
        s = self.floor(biome_index, variant)
        o = canvas()
        if style == "tree":
            pygame.draw.rect(o, (90, 60, 35), (7, 10, 3, 6))
            pygame.draw.circle(o, (40, 100, 40), (8, 7), 6)
            pygame.draw.circle(o, (70, 140, 60), (6, 5), 3)
        elif style == "pillar":
            stone = self._content.biomes[biome_index].wall
            pygame.draw.rect(o, shade(stone, 1.25), (4, 2, 8, 13))
            pygame.draw.rect(o, shade(stone, 1.6), (3, 1, 10, 2))
            pygame.draw.rect(o, shade(stone, 1.6), (3, 14, 10, 2))
            pygame.draw.line(o, shade(stone, 0.95), (7, 3), (7, 13))
        elif style == "crystal":
            pygame.draw.polygon(o, (120, 200, 240), [(8, 0), (12, 6), (10, 15), (5, 15), (3, 6)])
            pygame.draw.polygon(o, (200, 240, 255), [(8, 1), (9, 7), (7, 13), (5, 7)])
        s.blit(finish(o), (0, 0))
        return s

    def stairs_down(self, biome_index: int, variant: int) -> pygame.Surface:
        s = self.floor(biome_index, variant)
        pygame.draw.rect(s, (10, 8, 12), (4, 4, 24, 24))
        for i in range(4):
            tone = 120 - i * 25
            pygame.draw.rect(s, (tone, tone - 10, tone - 20), (4 + i * 3, 4 + i * 6, 24 - i * 6, 5))
        pygame.draw.rect(s, (200, 160, 80), (4, 4, 24, 24), 2)
        return s

    def stairs_up(self, biome_index: int, variant: int) -> pygame.Surface:
        s = self.floor(biome_index, variant)
        for i in range(4):
            tone = 90 + i * 30
            pygame.draw.rect(
                s, (tone, tone - 10, tone - 20), (4 + i * 3, 22 - i * 6, 24 - i * 6, 5)
            )
        pygame.draw.rect(s, (120, 200, 240), (4, 4, 24, 24), 2)
        return s
