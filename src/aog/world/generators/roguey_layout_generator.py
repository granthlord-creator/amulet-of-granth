"""
Classes or Structs:
    RogueyLayoutGenerator: Layout of a three by three grid of cells, like the original Rogue.

Purpose:
    This module builds the Old Garrison layout.
    Each grid cell holds a room, a room within a room, a small maze or a bare junction.
    The grid shape gives the floor a planned, military feel.

Description:
    RogueyLayoutGenerator is a BaseLayoutGenerator Strategy.
    It fills each cell by a weighted choice and remembers the cell's centre.
    Neighbouring cells are then joined, always along the first row and column and sometimes
    elsewhere.
"""

from __future__ import annotations

import random

from aog.core.types import Point
from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.carving import carve_corridor, carve_maze, carve_rect
from aog.world.tile_type import TileType

COLS, ROWS = 3, 3


class RogueyLayoutGenerator(BaseLayoutGenerator):
    name = "roguey"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        cw, ch = (game_map.width - 2) // COLS, (game_map.height - 2) // ROWS
        centers: dict[tuple[int, int], Point] = {}
        for c in range(COLS):
            for r in range(ROWS):
                centers[(c, r)] = self._fill_cell(game_map, rng, 1 + c * cw, 1 + r * ch, cw, ch)
        for c in range(COLS):
            for r in range(ROWS):
                if c + 1 < COLS and (r == 0 or rng.random() < 0.6):
                    carve_corridor(game_map, rng, centers[(c, r)], centers[(c + 1, r)])
                if r + 1 < ROWS and (c == 0 or rng.random() < 0.6):
                    carve_corridor(game_map, rng, centers[(c, r)], centers[(c, r + 1)])

    @staticmethod
    def _fill_cell(
        game_map: GameMap, rng: random.Random, bx: int, by: int, cw: int, ch: int
    ) -> Point:
        tiles = game_map.tiles
        kind = rng.choices(["room", "inner", "maze", "junction"], [6, 2, 1, 1])[0]
        if kind == "junction":
            cx, cy = bx + rng.randint(2, cw - 3), by + rng.randint(2, ch - 3)
            tiles[cx, cy] = TileType.FLOOR
            return cx, cy
        w, h = rng.randint(6, cw - 3), rng.randint(5, ch - 3)
        x, y = bx + rng.randint(1, cw - w - 1), by + rng.randint(1, ch - h - 1)
        if kind == "maze":
            carve_maze(game_map, rng, x | 1, y | 1, x + w - 1, y + h - 1, braid=0.2)
            tiles[x + w // 2, y : y + h] = TileType.FLOOR
        else:
            carve_rect(game_map, x, y, w, h)
            if kind == "inner" and w >= 8 and h >= 7:
                tiles[x + 2 : x + w - 2, y + 2] = TileType.WALL
                tiles[x + 2 : x + w - 2, y + h - 3] = TileType.WALL
                tiles[x + 2, y + 2 : y + h - 2] = TileType.WALL
                tiles[x + w - 3, y + 2 : y + h - 2] = TileType.WALL
                tiles[x + w // 2, y + 2] = TileType.FLOOR
        return x + w // 2, y + h // 2
