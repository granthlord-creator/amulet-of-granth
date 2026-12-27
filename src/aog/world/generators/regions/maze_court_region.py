"""
Classes or Structs:
    MazeCourtRegion: Open courtyard with a small maze standing in the middle.

Purpose:
    This module keeps mazes as a flavour instead of a whole floor.
    The open ring around the maze lets the player walk past or duck inside.
    Enemies can lose sight of the player between the inner walls.

Description:
    MazeCourtRegion is a BaseRegion Strategy that carves a court and walls its centre back up.
    The braided carve_maze helper then cuts the maze, and two or more gates open it to the ring.
    The ring is two or three tiles wide, chosen per court.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.carving import carve_maze, carve_rect
from aog.world.generators.regions.base_region import BaseRegion, RegionBox
from aog.world.tile_type import TileType


class MazeCourtRegion(BaseRegion):
    name = "maze_court"
    weight = 9

    def carve(self, game_map: GameMap, rng: random.Random, box: RegionBox) -> None:
        carve_rect(game_map, box.x, box.y, box.w, box.h)
        ring = rng.randint(2, 3)
        x0, y0 = box.x + ring, box.y + ring
        w, h = (box.w - ring * 2 - 1) | 1, (box.h - ring * 2 - 1) | 1
        if w < 5 or h < 5:
            return
        game_map.tiles[x0 : x0 + w, y0 : y0 + h] = TileType.WALL
        carve_maze(game_map, rng, x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, braid=0.25)
        for _ in range(rng.randint(2, 4)):
            across = x0 + 1 + 2 * rng.randrange((w - 1) // 2)
            down = y0 + 1 + 2 * rng.randrange((h - 1) // 2)
            gates = ((across, y0), (across, y0 + h - 1), (x0, down), (x0 + w - 1, down))
            game_map.tiles[rng.choice(gates)] = TileType.FLOOR
