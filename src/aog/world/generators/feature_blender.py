"""
Classes or Structs:
    FeatureBlender: Stamps patches of other terrain into a single-style layout.

Purpose:
    This module stops the classic layouts from being the same from end to end.
    A town may have a cave-in, and a cave may hide a block of cells.
    The player can no longer guess the rest of a floor from its first room.

Description:
    FeatureBlender takes a dealt selection of region Strategies from RegionRegistry.
    Every patch first becomes solid rock in a random box and is then filled by its region.
    LevelGenerator runs the RegionConnector afterwards, which joins patches to their surroundings.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.regions import RegionBox, RegionRegistry
from aog.world.tile_type import TileType


class FeatureBlender:
    def __init__(self, regions: RegionRegistry | None = None) -> None:
        self._regions = regions or RegionRegistry()

    def blend(
        self, game_map: GameMap, rng: random.Random, allowed: tuple[str, ...] = ()
    ) -> None:
        for region in self._regions.deal(rng, rng.randint(2, 4), allowed):
            w, h = rng.randint(11, 22), rng.randint(9, 15)
            x = rng.randint(1, game_map.width - w - 1)
            y = rng.randint(1, game_map.height - h - 1)
            game_map.tiles[x : x + w, y : y + h] = TileType.WALL
            region.carve(game_map, rng, RegionBox(x + 1, y + 1, w - 2, h - 2))
