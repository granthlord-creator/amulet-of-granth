"""
Classes or Structs:
    StairPlacer: Chooses the arrival point and places the up and down stairs.

Purpose:
    This module decides where the player arrives and where the floor is left.
    The down stairs are always far away, so each floor must be crossed.
    The up stairs sit on the arrival tile so you can always go back.

Description:
    StairPlacer picks a random floor tile as the start and turns it into up stairs when needed.
    Walking distances from the start are measured with a Dijkstra map.
    The down stairs go on a random tile in the farthest ten percent of the floor.
"""

from __future__ import annotations

import random

import numpy as np

from aog.world.constants import STAIRS_DOWN_PERCENTILE
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

UNPLACED = (0, 0)


class StairPlacer:
    def place(self, game_map: GameMap, rng: random.Random, up: bool, down: bool) -> None:
        if game_map.start == UNPLACED:
            xs, ys = np.nonzero(game_map.tiles == TileType.FLOOR)
            i = rng.randrange(len(xs))
            game_map.start = (int(xs[i]), int(ys[i]))
        if up:
            game_map.tiles[game_map.start] = TileType.STAIRS_UP
            game_map.stairs_up = game_map.start
        game_map.finalize()
        if not down:
            return
        dist = game_map.distances_from(*game_map.start)
        dist = np.where(game_map.tiles == TileType.FLOOR, dist, -1)
        far = np.argwhere(dist >= np.percentile(dist[dist >= 0], STAIRS_DOWN_PERCENTILE))
        fx, fy = (int(v) for v in far[rng.randrange(len(far))])
        game_map.tiles[fx, fy] = TileType.STAIRS_DOWN
        game_map.stairs_down = (fx, fy)
        game_map.finalize()
