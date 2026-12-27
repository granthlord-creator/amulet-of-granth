"""
Classes or Structs:
    HallLayoutGenerator: Layout of one vast octagonal hall with rows of pillars.

Purpose:
    This module builds the Great Hall of Cinders.
    A huge open space with pillars makes sight lines the main tactical question.
    It contrasts sharply with the tight mazes and tunnels.

Description:
    HallLayoutGenerator is a BaseLayoutGenerator Strategy.
    It opens every tile whose distance from the edges exceeds a random corner cut.
    Pillars are then dropped on a regular grid, each with a sixty-five percent chance.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.tile_type import TileType


class HallLayoutGenerator(BaseLayoutGenerator):
    name = "hall"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        width, height = game_map.width, game_map.height
        cut = rng.randint(6, 10)
        for x in range(2, width - 2):
            for y in range(2, height - 2):
                dx = min(x - 2, width - 3 - x)
                dy = min(y - 2, height - 3 - y)
                if dx + dy >= cut:
                    game_map.tiles[x, y] = TileType.FLOOR
        step = rng.choice((4, 5, 6))
        for x in range(8, width - 8, step):
            for y in range(7, height - 7, step):
                if rng.random() < 0.65:
                    game_map.tiles[x, y] = TileType.OBSTACLE
