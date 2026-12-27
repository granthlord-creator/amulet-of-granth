"""
Classes or Structs:
    CellBlockRegion: Two rows of small cells along a central passage.

Purpose:
    This module adds cramped quarters where fights happen in doorways.
    Some cells are joined through a hole in the wall, so a chase can take a turn.
    Not every cell has a door onto the passage, and those are left as solid rock.

Description:
    CellBlockRegion is a BaseRegion Strategy that splits the longer side into cells.
    The passage runs along the middle, and the block turns with the shape of its box.
    Cell widths, missing cells and broken partitions are all rolled separately.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.regions.base_region import BaseRegion, RegionBox
from aog.world.tile_type import TileType


class CellBlockRegion(BaseRegion):
    name = "cells"
    weight = 9

    def carve(self, game_map: GameMap, rng: random.Random, box: RegionBox) -> None:
        turned = box.h > box.w
        length, depth = (box.h, box.w) if turned else (box.w, box.h)
        middle, wide = depth // 2, rng.randint(1, 2)

        def dig(a0: int, a1: int, b0: int, b1: int) -> None:
            if turned:
                game_map.tiles[box.x + b0 : box.x + b1, box.y + a0 : box.y + a1] = TileType.FLOOR
            else:
                game_map.tiles[box.x + a0 : box.x + a1, box.y + b0 : box.y + b1] = TileType.FLOOR

        dig(0, length, middle, middle + wide)
        far = middle + wide
        for first, last, door in ((0, middle - 1, middle - 1), (far + 1, depth, far)):
            if last - first < 2:
                continue
            at, joined = 0, False
            while at + 3 <= length:
                size = min(rng.randint(3, 6), length - at)
                if rng.random() < 0.85:
                    dig(at, at + size, first, last)
                    gate = at + rng.randrange(size)
                    dig(gate, gate + 1, door, door + 1)
                    if joined and rng.random() < 0.35:
                        hole = rng.randrange(first, last)
                        dig(at - 1, at, hole, hole + 1)
                    joined = True
                else:
                    joined = False
                at += size + 1
