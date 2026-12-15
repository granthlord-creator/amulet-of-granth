"""
Classes or Structs:
    None

Purpose:
    This module tests that generated floors are always playable.
    Every floor tile must be reachable from the start, whatever the seed.
    Every layout Strategy must produce a connected map with both stairs.

Description:
    Reachability is checked with a tcod Dijkstra map from the player's start.
    Each layout is forced through the LevelGenerator's layout argument.
    The checks use the same tile types the game uses for walking.
"""

from __future__ import annotations

import random

import numpy as np
import tcod

from aog.world.tile_type import TileType


def test_every_floor_tile_is_reachable(kit):
    walk_kinds = (TileType.FLOOR, TileType.STAIRS_DOWN, TileType.STAIRS_UP)
    for seed in range(25):
        world = kit.world(seed)
        game_map, start = world.game_map, world.player.position
        dist = tcod.path.maxarray(game_map.tiles.shape, dtype=np.int32)
        dist[start.x, start.y] = 0
        tcod.path.dijkstra2d(dist, game_map.walkable.astype(np.int32), 1, 1, out=dist)
        unreachable = np.isin(game_map.tiles, walk_kinds) & (dist == np.iinfo(np.int32).max)
        assert not unreachable.any(), f"seed {seed} has unreachable floor"


def test_every_layout_is_connected(kit):
    generator = kit.rules.levels
    for name in generator.layouts.names:
        for seed in range(4):
            game_map = generator.generate(
                random.Random(seed), 0, 6, up=True, down=True, layout=name
            )
            dist = game_map.distances_from(*game_map.start)
            assert not (game_map.walkable & (dist == np.iinfo(np.int32).max)).any(), (name, seed)
            assert game_map.stairs_down and game_map.stairs_up, name
