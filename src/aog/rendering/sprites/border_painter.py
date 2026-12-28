"""
Classes or Structs:
    BorderPainter: Lays a row of kerb stones where a themed area begins.

Purpose:
    This module gives a themed area a clear edge inside a larger hall.
    The player can decide to step over it or to walk around.
    Floors with only one look are left untouched.

Description:
    BorderPainter compares the biome of neighbouring open tiles on the finished GameMap.
    The stones lie on the side of the biome with the higher index, which is always the theme.
    It paints straight onto the map surface once, together with the tiles.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.rendering.constants import TILE
from aog.rendering.sprites.pixel_canvas import shade
from aog.rendering.sprites.tile_painter import TilePainter
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

SIDES = ((0, -1), (0, 1), (-1, 0), (1, 0))
STONE, GAP, THICK = TILE // 4, 2, 4


class BorderPainter:
    @classmethod
    def paint(cls, surface: pygame.Surface, game_map: GameMap, tiles: TilePainter) -> None:
        if not game_map.area_ground:
            return
        open_ground = game_map.tiles != TileType.WALL
        for x, y in np.argwhere(open_ground).tolist():
            here = int(game_map.biome[x, y])
            for dx, dy in SIDES:
                near = (x + dx, y + dy)
                if game_map.in_bounds(*near) and open_ground[near] and game_map.biome[near] < here:
                    cls._edge(surface, (x * TILE, y * TILE), (dx, dy), tiles.kerb(here))

    @staticmethod
    def _edge(
        surface: pygame.Surface,
        corner: tuple[int, int],
        side: tuple[int, int],
        color: tuple[int, int, int],
    ) -> None:
        left, top = corner
        for step in range(0, TILE, STONE):
            if side[0]:
                x = left if side[0] < 0 else left + TILE - THICK
                box = pygame.Rect(x, top + step, THICK, STONE - GAP)
            else:
                y = top if side[1] < 0 else top + TILE - THICK
                box = pygame.Rect(left + step, y, STONE - GAP, THICK)
            surface.fill(color, box)
            surface.fill(shade(color, 1.2), (box.x, box.y, box.w, GAP))
