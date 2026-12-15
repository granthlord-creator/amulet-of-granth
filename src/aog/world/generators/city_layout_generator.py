"""
Classes or Structs:
    CityLayoutGenerator: Layout of a ruined walled town with hollow buildings.

Purpose:
    This module builds the Ruined Ward.
    Open streets between buildings give many routes and ambush corners.
    Most buildings are hollow with one door, and some lots are empty plazas.

Description:
    CityLayoutGenerator is a BaseLayoutGenerator Strategy.
    It opens the whole interior and then raises buildings on a regular grid of lots.
    Each hollow building gets a single door on a random side.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.tile_type import TileType


class CityLayoutGenerator(BaseLayoutGenerator):
    name = "city"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        width, height = game_map.width, game_map.height
        game_map.tiles[2 : width - 2, 2 : height - 2] = TileType.FLOOR
        bw, bh = rng.randint(6, 9), rng.randint(5, 7)
        for x in range(4, width - bw - 3, bw + 3):
            for y in range(4, height - bh - 3, bh + 3):
                if rng.random() < 0.2:
                    continue
                self._building(game_map, rng, x, y, bw - rng.randint(0, 2), bh - rng.randint(0, 1))

    @staticmethod
    def _building(game_map: GameMap, rng: random.Random, x: int, y: int, w: int, h: int) -> None:
        tiles = game_map.tiles
        tiles[x : x + w, y : y + h] = TileType.WALL
        if rng.random() >= 0.85:
            return
        tiles[x + 1 : x + w - 1, y + 1 : y + h - 1] = TileType.FLOOR
        doors = ((x + w // 2, y), (x + w // 2, y + h - 1), (x, y + h // 2), (x + w - 1, y + h // 2))
        tiles[doors[rng.randrange(4)]] = TileType.FLOOR
