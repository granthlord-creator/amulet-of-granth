"""
Classes or Structs:
    None

Purpose:
    This module tests the debug arena's map.
    The arena must be the same for every seed apart from cosmetic tile variants.
    It must be open, walled in and have cover to test projectiles against.

Description:
    Maps are built with ArenaMapBuilder from different seeded random streams.
    Reachability uses the map's own Dijkstra helper from the start tile.
    The layout is also checked through the LayoutRegistry so data can name it.
"""

from __future__ import annotations

import random

import numpy as np

from aog.world.generators.arena_map_builder import ArenaMapBuilder
from aog.world.generators.layout_registry import LayoutRegistry
from aog.world.tile_type import TileType


def test_arena_is_walled_open_and_connected():
    game_map = ArenaMapBuilder().build(random.Random(1))
    assert not game_map.walkable[0, :].any() and not game_map.walkable[:, 0].any()
    assert not game_map.walkable[-1, :].any() and not game_map.walkable[:, -1].any()
    assert game_map.walkable[game_map.start]
    dist = game_map.distances_from(*game_map.start)
    assert not (game_map.walkable & (dist == np.iinfo(np.int32).max)).any()
    assert (game_map.tiles == TileType.OBSTACLE).any() and game_map.stairs_down is None


def test_arena_terrain_does_not_depend_on_seed():
    first = ArenaMapBuilder().build(random.Random(1))
    second = ArenaMapBuilder().build(random.Random(99))
    assert (first.tiles == second.tiles).all() and first.start == second.start


def test_arena_layout_is_registered():
    assert "arena" in LayoutRegistry().names
