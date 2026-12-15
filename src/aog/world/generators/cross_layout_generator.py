"""
Classes or Structs:
    CrossLayoutGenerator: Layout of a huge cross with rooms tucked into its corners.

Purpose:
    This module builds the Crossroads of Ash.
    Two broad avenues meet in the middle, so monsters converge from four sides.
    Corner rooms give places to retreat to.

Description:
    CrossLayoutGenerator is a BaseLayoutGenerator Strategy.
    It carves a horizontal and a vertical band of random widths through the centre.
    Each corner gets a room with a three in four chance, linked back to one of the bands.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.carving import carve_corridor, carve_rect
from aog.world.tile_type import TileType


class CrossLayoutGenerator(BaseLayoutGenerator):
    name = "cross"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        w, h = game_map.width, game_map.height
        hw, hh = rng.randint(4, 9), rng.randint(3, 6)
        game_map.tiles[2 : w - 2, h // 2 - hh : h // 2 + hh] = TileType.FLOOR
        game_map.tiles[w // 2 - hw : w // 2 + hw, 2 : h - 2] = TileType.FLOOR
        corners = (
            (w // 5, h // 5),
            (w * 4 // 5, h // 5),
            (w // 5, h * 4 // 5),
            (w * 4 // 5, h * 4 // 5),
        )
        for cx, cy in corners:
            if rng.random() < 0.75:
                rw, rh = rng.randint(6, 10), rng.randint(4, 7)
                carve_rect(game_map, cx - rw // 2, cy - rh // 2, rw, rh)
                target = (w // 2, cy) if rng.random() < 0.5 else (cx, h // 2)
                carve_corridor(game_map, rng, (cx, cy), target)
