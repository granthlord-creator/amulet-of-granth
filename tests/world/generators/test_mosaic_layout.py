"""
Classes or Structs:
    None

Purpose:
    This module tests that floors mix several kinds of terrain.
    No floor may be one big maze, and neighbouring seeds must not look alike.
    Each region Strategy must stay inside the box it was given.

Description:
    Regions are carved alone on an empty map and compared with their box.
    Whole floors come from the LevelGenerator with many seeds.
    Sight radius is checked here too because it shapes how floors are explored.
"""

from __future__ import annotations

import random

from aog.systems.constants import SIGHT_RADIUS
from aog.world.game_map import GameMap
from aog.world.generators.regions import RegionBox, RegionRegistry
from aog.world.tile_type import TileType


def test_regions_stay_inside_their_box():
    for region in RegionRegistry().regions:
        for seed in range(40):
            rng = random.Random(seed)
            game_map = GameMap(72, 46)
            box = RegionBox(9, 7, rng.randint(8, 40), rng.randint(7, 30))
            region.carve(game_map, rng, box)
            opened = game_map.tiles != TileType.WALL
            assert opened.any(), region.name
            opened[box.x : box.x + box.w, box.y : box.y + box.h] = False
            assert not opened.any(), (region.name, seed)


def test_deal_is_varied():
    for seed in range(50):
        dealt = RegionRegistry().deal(random.Random(seed), 7)
        assert len({region.name for region in dealt}) >= 3


def test_no_labyrinth_floors_and_plenty_of_themes(kit):
    assert "maze" not in kit.rules.levels.layouts.names
    styles = set()
    for seed in range(40):
        game_map = kit.rules.levels.generate(random.Random(seed), 0, 5, up=True)
        styles.add(game_map.theme or game_map.layout)
    assert len(styles) >= 7


def test_sight_is_limited(kit):
    world = kit.open_field(kit.world(3))
    x, y = world.player.position.point
    assert world.is_visible(x + SIGHT_RADIUS - 1, y) and not world.is_visible(x + 12, y)
