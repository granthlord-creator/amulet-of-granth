"""
Classes or Structs:
    ArenaLayoutGenerator: Strategy that carves the fixed open test room of the debug arena.

Purpose:
    This module shapes the controlled room where weapons and spells are tried out.
    One big open hall makes every monster visible and every shot easy to follow.
    A few pillars and a low wall give arrows and missiles something to hit.

Description:
    ArenaLayoutGenerator implements the BaseLayoutGenerator Strategy under the name arena.
    It ignores the random stream, so the room is identical for every seed.
    Cover is placed symmetrically around the centre and the map edge stays solid wall.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.tile_type import TileType

PILLAR_OFFSETS: tuple[tuple[int, int], ...] = ((-8, -5), (8, -5), (-8, 5), (8, 5))
COVER_WALL_LENGTH = 5
COVER_WALL_OFFSET = 10


class ArenaLayoutGenerator(BaseLayoutGenerator):
    name = "arena"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        width, height = game_map.width, game_map.height
        game_map.tiles[1 : width - 1, 1 : height - 1] = TileType.FLOOR
        cx, cy = width // 2, height // 2
        for dx, dy in PILLAR_OFFSETS:
            self._block(game_map, cx + dx, cy + dy, TileType.WALL)
        top = cy - COVER_WALL_LENGTH // 2
        for y in range(top, top + COVER_WALL_LENGTH):
            self._block(game_map, cx + COVER_WALL_OFFSET, y, TileType.OBSTACLE)

    @staticmethod
    def _block(game_map: GameMap, x: int, y: int, tile: TileType) -> None:
        if 0 < x < game_map.width - 1 and 0 < y < game_map.height - 1:
            game_map.tiles[x, y] = tile
