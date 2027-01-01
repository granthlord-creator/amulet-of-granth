"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests make sure that no part of a floor hides behind a corner gap.
    A player once could not find the stairs down because of one.
    Auto-explore has to show the stairs on every floor it calls finished.

Description:
    Small hand-made maps check the CornerOpener on its own.
    Generated floors are flooded without diagonal steps, which must reach every tile.
    The run with the missing stairs is explored to the end by AutoExploreStrategy.
"""

from __future__ import annotations

import random

import numpy as np

from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.world.game_map import GameMap
from aog.world.generators.component_labeler import ComponentLabeler
from aog.world.generators.corner_opener import CornerOpener
from aog.world.tile_type import TileType

SEED_WITH_HIDDEN_STAIRS = 535021


def areas(open_tiles: np.ndarray) -> int:
    return len(ComponentLabeler.label(open_tiles, corners=False)[1]) - 1


def test_a_corner_gap_is_opened_both_ways():
    for flip in (False, True):
        game_map = GameMap(12, 12)
        for x, y in ((2, 2), (5, 5)):
            game_map.tiles[x : x + 3, y : y + 3] = TileType.FLOOR
        if flip:
            game_map.tiles[:] = game_map.tiles[::-1].copy()
        assert areas(game_map.tiles == TileType.FLOOR) == 2
        CornerOpener().open(game_map)
        assert areas(game_map.tiles == TileType.FLOOR) == 1
        assert np.count_nonzero(game_map.tiles == TileType.FLOOR) == 19


def test_no_floor_hides_behind_a_corner(kit):
    biome = kit.content.biome_index("dungeon")
    for seed in range(60):
        game_map = kit.rules.levels.generate(random.Random(seed), biome, 1 + seed % 14, up=True)
        assert areas(game_map.walkable) == 1, seed


def test_auto_explore_shows_the_stairs(kit):
    for seed in (SEED_WITH_HIDDEN_STAIRS, 1, 2):
        world = kit.world(seed, "rogue", "halfling")
        kit.rules.floors.enter(world, 2)
        world.entities[:] = [world.player]
        world.gold_piles.clear()
        explored, ignore = world.visible.copy(), set(world.floor_items)
        for _ in range(4000):
            decision = AutoExploreStrategy().decide(world, explored, ignore)
            if decision.is_stop:
                break
            world.player.position.x += decision.direction[0]
            world.player.position.y += decision.direction[1]
            kit.rules.fov.update(world)
            explored |= world.visible
        assert decision.is_stop and explored[world.game_map.stairs_down], seed
