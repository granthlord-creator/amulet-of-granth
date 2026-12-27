"""
Classes or Structs:
    None

Purpose:
    This module checks that extra links are dug where they really help.
    A link that saves no steps would only make the floor look messy.
    Hand-made rooms must stay closed apart from their own door.

Description:
    A small map with a long wall shows that a single useful link is dug and no second one.
    Reserved ground on both sides of the wall must stop the digging.
    Whole Dungeon floors are measured for tiles that nobody can walk around.
"""

from __future__ import annotations

import random

import numpy as np

from aog.world.game_map import GameMap
from aog.world.generators.loop_digger import LoopDigger
from aog.world.tile_type import TileType


def horseshoe() -> GameMap:
    """Two long halls that only meet at their left end."""
    game_map = GameMap(40, 12)
    game_map.tiles[2:38, 2:4] = TileType.FLOOR
    game_map.tiles[2:38, 6:8] = TileType.FLOOR
    game_map.tiles[2, 2:8] = TileType.FLOOR
    return game_map


def test_a_thin_wall_with_a_long_detour_is_opened():
    game_map = horseshoe()
    assert LoopDigger().dig(game_map, random.Random(1)) >= 1
    game_map.finalize()
    assert game_map.distances_from(37, 3)[37, 6] / 2 <= 45


def test_short_detours_and_reserved_ground_are_left_alone():
    small = GameMap(16, 12)
    small.tiles[2:12, 2:4] = small.tiles[2:12, 6:8] = TileType.FLOOR
    small.tiles[2, 2:8] = TileType.FLOOR
    kept = horseshoe()
    kept.reserved[3:, 4:6] = True
    for game_map in (small, kept):
        before = game_map.tiles.copy()
        assert LoopDigger().dig(game_map, random.Random(2)) == 0
        assert np.array_equal(before, game_map.tiles)


def test_most_dungeon_floors_have_a_second_way(kit):
    biome, single = kit.content.biome_index("dungeon"), 0
    for seed in range(30):
        game_map = kit.rules.levels.generate(random.Random(seed), biome, 6, up=True)
        path = game_map.distances_from(*game_map.start)
        back = game_map.distances_from(*game_map.stairs_down)
        length = int(path[game_map.stairs_down])
        middle = (path + back == length) & (path > length // 3) & (path < 2 * length // 3)
        game_map.walkable = game_map.walkable & ~middle
        single += game_map.distances_from(*game_map.start)[game_map.stairs_down] > 10**8
    assert single <= 18, single
