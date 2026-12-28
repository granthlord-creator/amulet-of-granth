"""
Classes or Structs:
    None (tests of the coffins).

Purpose:
    These tests protect the coffins as places to search and to fear.
    Opening one must cost a turn, give its item once and never lose it.
    Ghouls must sleep in coffins and nowhere else.

Description:
    The tests enter real floors of the Crypts and walk into their coffins.
    Several seeds are checked, because the coffins are placed at random.
    The shared kit from conftest provides the rules and the content.
"""

from __future__ import annotations

import pytest

from aog.content.constants import SLEEPING
from aog.world.tile_type import TileType


@pytest.fixture
def crypt(kit):
    timeline = kit.timeline(8)
    kit.rules.floors.enter(timeline.world, 16)
    kit.clear_monsters(timeline.world)
    return timeline


def stand_below(kit, world, tile):
    world.player.position.move_to(tile[0], tile[1] + 1)
    kit.rules.fov.update(world)


def test_opening_costs_a_turn_and_gives_the_item_once(kit, crypt):
    world = crypt.world
    tile = next(t for t, key in world.coffins.items() if key)
    key, turns = world.coffins[tile], len(world.floor_items)
    stand_below(kit, world, tile)
    here = world.player.position.point
    assert kit.step(crypt, "move", 0, -1) is not None
    world = crypt.world
    assert tile not in world.coffins and world.player.position.point == here
    assert key in world.floor_items.values() and len(world.floor_items) == turns + 1
    assert kit.step(crypt, "move", 0, -1) is None


def test_other_furniture_is_just_in_the_way(kit, crypt):
    world = crypt.world
    tile = next(iter(world.coffins))
    world.coffins.clear()
    stand_below(kit, world, tile)
    assert kit.step(crypt, "move", 0, -1) is None


def test_ghouls_sleep_unseen_in_coffins(kit):
    found = 0
    for seed in range(6):
        floors = kit.rules.floors._dungeon.build_biome(seed, "crypt_tombs", set())
        for floor, state in floors.items():
            for ghoul in (m for m in state.monsters if m.monster.kind == "ghoul"):
                spot = ghoul.position.point
                if spot in state.game_map.area_ground or ghoul.monster.pastime.kind != SLEEPING:
                    continue  # Those of a plague crypt are up and about.
                found += 1
                assert spot in state.game_map.coffins, (seed, floor)
                assert not state.coffins.get(spot) and ghoul.monster.pastime.kind == SLEEPING
    assert found > 10


def test_a_ghoul_shows_itself_when_it_wakes(kit, crypt):
    world = crypt.world
    tile = next(iter(world.coffins))
    ghoul = kit.place(world, "ghoul", tile)
    ghoul.monster.pastime.kind = SLEEPING
    stand_below(kit, world, tile)
    assert world.lurking(ghoul) and not world.spotted(ghoul)
    ghoul.awareness.notice(world.player.position.point)
    assert world.spotted(ghoul)
    world.player.position.move_to(tile[0], tile[1] + 4)
    world.player.health.hp = 900
    for _ in range(6):
        kit.step(crypt, "wait")
    ghoul = crypt.world.entity(ghoul.eid)
    assert crypt.world.game_map.tiles[ghoul.position.point] == TileType.FLOOR
