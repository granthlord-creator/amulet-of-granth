"""
Classes or Structs:
    None (tests of the floors of the Crypts).

Purpose:
    These tests protect the ten floors of the Crypts from broken maps.
    Furniture blocks the way, so it must never cut a floor in two.
    The Queen's hall must stay the same room every time.

Description:
    Whole biomes are built by the real DungeonFactory for several seeds.
    Reachability is measured from the arrival point of each floor.
    The shared kit from conftest provides the rules and the content.
"""

from __future__ import annotations

from collections import Counter

import numpy as np

from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

STAGES = ("crypt_tombs", "crypt_chapels", "crypt_royal", "crypt_hall")


def build(kit, seed):
    floors = {}
    for stage in STAGES:
        floors |= kit.rules.floors._dungeon.build_biome(seed, stage, set())
    return floors


def test_everything_can_be_reached(kit):
    for seed in range(5):
        floors = build(kit, seed)
        assert sorted(floors) == list(kit.content.branch_floors(16))
        for number, state in floors.items():
            game_map = state.game_map
            reach = game_map.distances_from(*game_map.start)
            lost = reach == np.iinfo(np.int32).max
            assert not (game_map.walkable & lost).any(), (seed, number)
            for x, y in game_map.coffins:
                assert not lost[x - 1 : x + 2, y - 1 : y + 2].all(), (seed, number)
            assert (game_map.stairs_down is None) == (number == kit.content.last_floor)


def test_floors_are_crowded_but_not_more_than_planned(kit):
    totals = Counter()
    for seed in range(6):
        for number, state in build(kit, seed).items():
            kinds = Counter(m.monster.kind for m in state.monsters)
            totals[number] += kinds.total()
            assert kinds.total() <= kit.content.floors[number - 1].size * 1.15 + 8, number
            assert not set(kinds) & {"goblin", "slime", "rat", "cave_bat", "ogre", "hunter"}
            if number < 25:
                assert kinds["skeleton"] and kinds["bone_priest"] <= 7, (seed, number, kinds)
    assert totals[24] > totals[16]


def test_the_hall_waits_for_its_queen(kit):
    first, second = (build(kit, seed)[25] for seed in (1, 2))
    assert np.array_equal(first.game_map.tiles, second.game_map.tiles)
    props = Counter(first.game_map.prop[first.game_map.prop > 0].tolist())
    assert props[PropType.ROYAL_COFFIN] == 4
    assert props[PropType.THRONE] == props[PropType.ROYAL_GRAVE] == 1
    assert len(first.monsters) == len(kit.content.floors[24].guards)


def test_floors_are_counted_within_their_branch(kit):
    names = [kit.content.place_name(n) for n in (1, 15, 16, 25)]
    assert names == ["Dungeon 1", "Dungeon 15", "Crypts 1", "Crypts 10"]
