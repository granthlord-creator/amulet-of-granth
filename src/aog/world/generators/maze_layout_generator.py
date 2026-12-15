"""
Classes or Structs:
    MazeLayoutGenerator: Layout of a sprawling braided labyrinth with a few chambers.

Purpose:
    This module builds the Ash Labyrinth that appears on deeper floors.
    Mazes make sight lines short and turn every corner into a risk.
    The few chambers give space to fight groups.

Description:
    MazeLayoutGenerator is a BaseLayoutGenerator Strategy.
    It fills the map with a braided maze on odd coordinates using carve_maze.
    Two to four rectangular chambers are then cut into the maze.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.carving import carve_maze, carve_rect


class MazeLayoutGenerator(BaseLayoutGenerator):
    name = "maze"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        width, height = game_map.width, game_map.height
        x1 = width - 3 if (width - 3) % 2 else width - 4
        y1 = height - 3 if (height - 3) % 2 else height - 4
        carve_maze(game_map, rng, 1, 1, x1, y1, braid=0.12)
        for _ in range(rng.randint(2, 4)):
            w, h = rng.randint(4, 7), rng.randint(3, 6)
            carve_rect(
                game_map, rng.randint(2, width - w - 2), rng.randint(2, height - h - 2), w, h
            )
