"""
Classes or Structs:
    PillarHallRegion: Large open hall with rows, rings or a scatter of pillars.

Purpose:
    This module gives floors a few big open spaces.
    Ranged enemies are dangerous here, and pillars are the only cover.
    The pillar pattern changes, so halls do not repeat.

Description:
    PillarHallRegion is a BaseRegion Strategy that carves the box with cut corners.
    It then places obstacles in one of three patterns and leaves a random share out.
    Obstacles never touch the hall's edge, so nobody can be walled in.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.regions.base_region import BaseRegion, RegionBox
from aog.world.tile_type import TileType


class PillarHallRegion(BaseRegion):
    name = "hall"
    weight = 11

    def carve(self, game_map: GameMap, rng: random.Random, box: RegionBox) -> None:
        cut = rng.randint(0, min(box.w, box.h) // 3)
        pattern, step = rng.choice(("rows", "ring", "scatter")), rng.choice((3, 4, 5))
        for i in range(box.w):
            for j in range(box.h):
                dx, dy = min(i, box.w - 1 - i), min(j, box.h - 1 - j)
                if dx + dy < cut:
                    continue
                inside = min(dx, dy) >= 2 and dx + dy >= cut + 2
                pillar = inside and self._pillar(rng, pattern, step, i, j, min(dx, dy))
                tile = TileType.OBSTACLE if pillar else TileType.FLOOR
                game_map.tiles[box.x + i, box.y + j] = tile

    @staticmethod
    def _pillar(rng: random.Random, pattern: str, step: int, i: int, j: int, edge: int) -> bool:
        if pattern == "rows":
            return i % step == 0 and j % step == 0 and rng.random() < 0.8
        if pattern == "ring":
            return edge == 2 and (i + j) % 2 == 0 and rng.random() < 0.8
        return rng.random() < 0.06
