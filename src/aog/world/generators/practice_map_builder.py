"""
Classes or Structs:
    PracticeMapBuilder: Builds a finished GameMap from the drawn rows of the practice floor.

Purpose:
    This module makes the practice floor look exactly the way it was drawn.
    Every new player learns in the same rooms, so every lesson is sure to happen.
    It also builds the empty landing behind the stairs, so no dungeon has to be generated.

Description:
    PracticeMapBuilder is a small Builder like the one for the debug arena.
    Walls, the start and the stairs have fixed letters, and any other letter is plain floor.
    Tile variants come from the given seeded random stream, so the map is fully deterministic.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

import numpy as np

from aog.world.constants import TILE_VARIANTS
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

WALL_MARK, START_MARK, STAIRS_MARK = "#", "@", ">"
LANDING = ("#####", "#...#", "#.@.#", "#...#", "#####")


class PracticeMapBuilder:
    @staticmethod
    def build(rows: Sequence[str], rng: random.Random) -> GameMap:
        width, height = len(rows[0]), len(rows)
        game_map = GameMap(width, height)
        game_map.layout = "practice"
        for y, row in enumerate(rows):
            for x, mark in enumerate(row):
                if mark != WALL_MARK:
                    game_map.tiles[x, y] = TileType.FLOOR
                if mark == START_MARK:
                    game_map.start = (x, y)
                elif mark == STAIRS_MARK:
                    game_map.tiles[x, y] = TileType.STAIRS_DOWN
                    game_map.stairs_down = (x, y)
        game_map.variant[:] = np.array(
            [[rng.randrange(TILE_VARIANTS) for _ in range(height)] for _ in range(width)],
            dtype=np.int8,
        )
        game_map.finalize()
        return game_map

    @classmethod
    def landing(cls, rng: random.Random) -> GameMap:
        """The little room behind the stairs, where the practice ends."""
        return cls.build(LANDING, rng)
