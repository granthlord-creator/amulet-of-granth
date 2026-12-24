"""
Classes or Structs:
    ChamberClusterRegion: Handful of overlapping rooms that melt into one odd shape.

Purpose:
    This module makes built rooms that are not plain rectangles.
    Overlapping chambers form L shapes, crosses and alcoves.
    Corners like these are natural places for an ambush.

Description:
    ChamberClusterRegion is a BaseRegion Strategy that stamps several rectangles and ellipses.
    Each new chamber is anchored on a tile inside the last one, so the cluster holds together.
    Sizes and the number of chambers come from the seeded stream.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.carving import carve_ellipse, carve_rect
from aog.world.generators.regions.base_region import BaseRegion, RegionBox


class ChamberClusterRegion(BaseRegion):
    name = "chambers"
    weight = 16

    def carve(self, game_map: GameMap, rng: random.Random, box: RegionBox) -> None:
        ax, ay = box.x + box.w // 2, box.y + box.h // 2
        for _ in range(rng.randint(2, 5)):
            w = rng.randint(4, max(5, box.w * 2 // 3))
            h = rng.randint(3, max(4, box.h * 2 // 3))
            x = min(max(box.x, ax - rng.randrange(w)), box.x + box.w - w)
            y = min(max(box.y, ay - rng.randrange(h)), box.y + box.h - h)
            shape = carve_ellipse if rng.random() < 0.3 and min(w, h) >= 5 else carve_rect
            shape(game_map, x, y, w, h)
            ax, ay = x + w // 2 + rng.randint(-1, 1), y + h // 2 + rng.randint(-1, 1)
