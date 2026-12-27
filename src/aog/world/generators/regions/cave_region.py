"""
Classes or Structs:
    CaveRegion: Region of rough natural cave with uneven edges.

Purpose:
    This module breaks up built rooms with patches of natural rock.
    Uneven walls give cover from arrows and places to slip past an enemy.
    No two patches have the same outline.

Description:
    CaveRegion is a BaseRegion Strategy running a small cellular automaton.
    Its border counts as rock, so the cave closes itself before the box ends.
    The starting density varies per patch, from open grottoes to tight pockets.
"""

from __future__ import annotations

import random

import numpy as np

from aog.world.game_map import GameMap
from aog.world.generators.regions.base_region import BaseRegion, RegionBox
from aog.world.tile_type import TileType


class CaveRegion(BaseRegion):
    name = "cave"
    weight = 14

    def carve(self, game_map: GameMap, rng: random.Random, box: RegionBox) -> None:
        rock = rng.uniform(0.38, 0.46)
        grid = np.array([[rng.random() < rock for _ in range(box.h)] for _ in range(box.w)])
        for _ in range(4):
            padded = np.pad(grid, 1, constant_values=True)
            count = sum(
                np.roll(np.roll(padded, dx, 0), dy, 1) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            )
            grid = count[1:-1, 1:-1] >= 5
        cx, cy = box.w // 2, box.h // 2
        grid[cx - 1 : cx + 2, cy - 1 : cy + 2] = False
        area = game_map.tiles[box.x : box.x + box.w, box.y : box.y + box.h]
        area[~grid] = TileType.FLOOR
