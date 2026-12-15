"""
Classes or Structs:
    CavesLayoutGenerator: Layout of erratic natural caverns from a cellular automaton.

Purpose:
    This module builds the Smoke Caverns layout.
    Organic cave shapes break up the square look of the built floors.
    Only the largest cave survives, so everything stays reachable.

Description:
    CavesLayoutGenerator is a BaseLayoutGenerator Strategy.
    It seeds random walls and then runs five smoothing passes with numpy neighbour sums.
    Region pruning in the level generator removes the smaller disconnected pockets.
"""

from __future__ import annotations

import random

import numpy as np

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.tile_type import TileType


class CavesLayoutGenerator(BaseLayoutGenerator):
    name = "caves"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        width, height = game_map.width, game_map.height
        grid = np.array([[rng.random() < 0.47 for _ in range(height)] for _ in range(width)])
        self._seal_border(grid)
        for _ in range(5):
            padded = np.pad(grid, 1, constant_values=True)
            neighbours = sum(
                np.roll(np.roll(padded, dx, 0), dy, 1) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            )[1:-1, 1:-1]
            grid = neighbours >= 5
            self._seal_border(grid)
        game_map.tiles[~grid] = TileType.FLOOR

    @staticmethod
    def _seal_border(grid: np.ndarray) -> None:
        grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
