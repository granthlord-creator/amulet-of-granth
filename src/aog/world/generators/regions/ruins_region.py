"""
Classes or Structs:
    RuinsRegion: Open ground littered with broken walls and roofless huts.

Purpose:
    This module creates half-open ground that is neither a room nor a corridor.
    Broken walls block arrows from some sides and leave gaps on others.
    Every fight here has more than one way in and out.

Description:
    RuinsRegion is a BaseRegion Strategy that clears the box and raises small house outlines.
    A random share of each outline has crumbled, which guarantees gaps in most of them.
    One doorway is always cleared, so no hut is ever sealed.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.carving import carve_rect
from aog.world.generators.regions.base_region import BaseRegion, RegionBox
from aog.world.tile_type import TileType


class RuinsRegion(BaseRegion):
    name = "ruins"
    weight = 11

    def carve(self, game_map: GameMap, rng: random.Random, box: RegionBox) -> None:
        carve_rect(game_map, box.x, box.y, box.w, box.h)
        for _ in range(max(1, box.w * box.h // 60)):
            w, h = rng.randint(4, 7), rng.randint(4, 6)
            if w > box.w - 2 or h > box.h - 2:
                continue
            x = rng.randint(box.x + 1, box.x + box.w - w - 1)
            y = rng.randint(box.y + 1, box.y + box.h - h - 1)
            self._hut(game_map, rng, x, y, w, h)

    @staticmethod
    def _hut(game_map: GameMap, rng: random.Random, x: int, y: int, w: int, h: int) -> None:
        crumbled = rng.uniform(0.15, 0.5)
        outline = [(i, j) for i in range(x, x + w) for j in (y, y + h - 1)]
        outline += [(i, j) for i in (x, x + w - 1) for j in range(y + 1, y + h - 1)]
        for tile in outline:
            if rng.random() >= crumbled:
                game_map.tiles[tile] = TileType.WALL
        game_map.tiles[x + 1 : x + w - 1, y + 1 : y + h - 1] = TileType.FLOOR
        doors = ((x + w // 2, y), (x + w // 2, y + h - 1), (x, y + h // 2), (x + w - 1, y + h // 2))
        game_map.tiles[rng.choice(doors)] = TileType.FLOOR
