"""
Classes or Structs:
    None (tests of the monsters of the Crypts).

Purpose:
    These tests protect what makes each monster of the Crypts special.
    Every one of them must leave the player a clear answer.
    A change in the numbers should not silently take that answer away.

Description:
    Monsters stand on an open field on the first floor of the Crypts.
    They act through the real MonsterBrain, one action at a time.
    The shared kit from conftest provides the rules and the content.
"""

from __future__ import annotations

import pytest

from aog.ai.monster_brain import MonsterBrain
from aog.events.monster_tolled_event import MonsterTolledEvent
from aog.world.tile_type import TileType


@pytest.fixture
def field(kit):
    world = kit.world(5)
    kit.rules.floors.enter(world, 16)
    kit.open_field(world)
    world.player.health.hp = 900
    return world


def put(kit, world, kind, dx, dy=0):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.awareness.notice((x, y))
    return monster


def body(kit, world, kind, dx, dy=0):
    victim = put(kit, world, kind, dx, dy)
    kit.rules.combat._death.kill(world, victim, [])
    return victim


def act(kit, world, monster):
    events, rules = [], kit.rules
    MonsterBrain(rules.combat, rules.spells, rules.zones, rules.monsters, rules.projectiles).act(
        world, monster, events
    )
    return events


def test_the_bell_rings_one_action_after_it_is_raised(kit, field):
    priest = put(kit, field, "bone_priest", 5)
    fallen = [body(kit, field, "skeleton", 3, dy) for dy in (-1, 1)]
    act(kit, field, priest)
    assert priest.monster.brain.ringing and not any(b.alive for b in fallen)
    events = act(kit, field, priest)
    assert any(isinstance(e, MonsterTolledEvent) for e in events)
    assert all(b.alive for b in fallen) and not priest.monster.brain.ringing


def test_stopping_the_priest_or_smashing_the_bodies_stops_the_dead(kit, field):
    priest, fallen = put(kit, field, "bone_priest", 5), body(kit, field, "skeleton", 3)
    act(kit, field, priest)
    priest.monster.brain.interrupt()
    assert not priest.monster.brain.ringing
    act(kit, field, priest)
    fallen.monster.remains = ""
    act(kit, field, priest)
    assert not fallen.alive


def test_without_bodies_the_bell_stays_down(kit, field):
    priest = put(kit, field, "bone_priest", 5)
    act(kit, field, priest)
    assert not priest.monster.brain.ringing


def test_a_hurt_ghoul_eats_a_body(kit, field):
    ghoul, meal = put(kit, field, "ghoul", 3), body(kit, field, "skeleton", 4)
    act(kit, field, ghoul)
    assert meal.monster.remains
    ghoul.health.hp = hurt = 10
    ghoul.position.move_to(meal.position.x + 1, meal.position.y)
    act(kit, field, ghoul)
    assert ghoul.health.hp > hurt and not meal.monster.remains


def test_a_wraith_crosses_walls_but_strikes_from_open_ground(kit, field):
    x, y = field.player.position.point
    field.game_map.tiles[x + 2 : x + 5] = TileType.WALL
    field.game_map.walkable[x + 2 : x + 5] = False
    wraith, inside, health = put(kit, field, "frost_wraith", 6), False, field.player.health.hp
    for _ in range(12):
        act(kit, field, wraith)
        in_stone = not field.game_map.walkable[wraith.position.point]
        inside = inside or in_stone
        if field.player.health.hp < health:
            assert not in_stone
            break
    assert inside and field.player.health.hp < health


def test_a_guardian_stands_before_the_priest(kit, field):
    priest, guardian = put(kit, field, "bone_priest", 6), put(kit, field, "crypt_guardian", 6, 1)
    for _ in range(4):
        act(kit, field, guardian)
    hero = field.player.position
    assert guardian.position.distance_to(hero) < priest.position.distance_to(hero)


def test_a_grave_robber_always_leaves_its_loot(kit, field):
    before = len(field.floor_items)
    body(kit, field, "grave_robber", 3)
    assert len(field.floor_items) > before
