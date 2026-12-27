"""
Classes or Structs:
    ArenaMapBuilder: Builds the finished GameMap of the debug arena.

Purpose:
    This module turns the arena layout into a playable map with a start tile.
    The arena needs no vaults, stairs, random obstacles or monster spots.
    Keeping it apart from LevelGenerator leaves the real dungeon pipeline untouched.

Description:
    ArenaMapBuilder is a small Builder that runs the ArenaLayoutGenerator Strategy and finalizes.
    The player starts left of centre so spawned monsters can be placed in front of them.
    Tile variants come from the given seeded random stream, so the map is fully deterministic.
"""

from __future__ import annotations

import random

import numpy as np

from aog.world.constants import TILE_VARIANTS
from aog.world.game_map import GameMap
from aog.world.generators.arena_layout_generator import ArenaLayoutGenerator

ARENA_WIDTH = 41
ARENA_HEIGHT = 27
START_OFFSET = 12


class ArenaMapBuilder:
    def __init__(self, width: int = ARENA_WIDTH, height: int = ARENA_HEIGHT) -> None:
        self._width = width
        self._height = height
        self._layout = ArenaLayoutGenerator()

    def build(self, rng: random.Random, biome_index: int = 0) -> GameMap:
        game_map = GameMap(self._width, self._height)
        game_map.biome[:] = biome_index
        game_map.layout = self._layout.name
        self._layout.carve(game_map, rng)
        game_map.start = (max(1, self._width // 2 - START_OFFSET), self._height // 2)
        width, height = self._width, self._height
        game_map.variant[:] = np.array(
            [[rng.randrange(TILE_VARIANTS) for _ in range(height)] for _ in range(width)],
            dtype=np.int8,
        )
        game_map.finalize()
        return game_map
