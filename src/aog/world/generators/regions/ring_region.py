"""
Classes or Structs:
    RingRegion: Round gallery circling an inner chamber.

Purpose:
    This module offers a loop the player can run around while abilities recover.
    The inner chamber is a tempting place for treasure with few exits.
    It also breaks the pattern of square rooms.

Description:
    RingRegion is a BaseRegion Strategy that measures each tile's distance from the centre.
    Tiles between two radii become the gallery and those near the centre the chamber.
    One to three spokes cut through the inner wall at random angles.
"""

from __future__ import annotations

import random
import math

from aog.world.game_map import GameMap
from aog.world.generators.regions.base_region import BaseRegion, RegionBox
from aog.world.tile_type import TileType


class RingRegion(BaseRegion):
    name = "ring"
    weight = 7

    def carve(self, game_map: GameMap, rng: random.Random, box: RegionBox) -> None:
        cx, cy = box.x + (box.w - 1) / 2, box.y + (box.h - 1) / 2
        rx, ry = box.w / 2, box.h / 2
        core = rng.uniform(0.35, 0.5)
        for x in range(box.x, box.x + box.w):
            for y in range(box.y, box.y + box.h):
                reach = math.hypot((x - cx) / rx, (y - cy) / ry)
                if reach <= core or 0.7 <= reach <= 1.0:
                    game_map.tiles[x, y] = TileType.FLOOR
        for _ in range(rng.randint(1, 3)):
            angle = rng.uniform(0, math.tau)
            for i in range(41):
                reach = i / 40 * 0.85
                x = round(cx + math.cos(angle) * rx * reach)
                y = round(cy + math.sin(angle) * ry * reach)
                game_map.tiles[x, y] = TileType.FLOOR
