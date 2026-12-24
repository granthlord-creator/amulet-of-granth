"""
Classes or Structs:
    ThroneHallLayoutGenerator: Carves Grumhold's hall with its throne and braziers.

Purpose:
    This module builds the Dungeon's boss floor.
    The hall is one big room, so the fight has space to move in.
    Two rows of braziers give every class a way to use fire.

Description:
    ThroneHallLayoutGenerator is a Strategy like the other layouts, but always looks the same.
    A short passage at the bottom holds the only stairs, and the boss waits at the top.
    Pillars stand between the braziers and stop boulders.
"""

from __future__ import annotations

import random

from aog.world.decor_type import DecorType
from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.tile_type import TileType

HALF_WIDTH, HALF_HEIGHT = 13, 8
PASSAGE_LENGTH = 6
BRAZIER_COLUMN, PILLAR_COLUMN = 6, 9
BRAZIER_ROWS = (-4, 0, 4)
PILLAR_ROWS = (-2, 2)


class ThroneHallLayoutGenerator(BaseLayoutGenerator):
    name = "throne_hall"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        cx, cy = game_map.width // 2, game_map.height // 2 - PASSAGE_LENGTH // 2
        tiles = game_map.tiles
        top, bottom = cy - HALF_HEIGHT, cy + HALF_HEIGHT
        tiles[cx - HALF_WIDTH : cx + HALF_WIDTH + 1, top : bottom + 1] = TileType.FLOOR
        tiles[cx - 1 : cx + 2, bottom + 1 : bottom + PASSAGE_LENGTH + 1] = TileType.FLOOR
        for side in (-1, 1):
            for row in BRAZIER_ROWS:
                tiles[cx + side * BRAZIER_COLUMN, cy + row] = TileType.BRAZIER
            for row in PILLAR_ROWS:
                tiles[cx + side * PILLAR_COLUMN, cy + row] = TileType.OBSTACLE
        for dx in (-2, -1, 1, 2):
            game_map.decor[cx + dx, top] = DecorType.BONES
        game_map.monster_spots.append((cx, top + 1))
        game_map.start = (cx, bottom + PASSAGE_LENGTH)
