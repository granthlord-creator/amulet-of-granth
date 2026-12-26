"""
Classes or Structs:
    None (tests of the bodies that can rise again).

Purpose:
    These tests protect the main rule of the Crypts.
    A body must stay harmless until something wakes it, and it may rise only once.
    Rewinding has to bring bodies back exactly as they were.

Description:
    A run is moved to the first floor of the Crypts and cleared to an open field.
    Monsters are killed through the real DeathSystem and raised through RemainsRules.
    The shared kit from conftest provides the rules and the content.
"""

from __future__ import annotations

import pytest

from aog.systems.remains import RemainsRules


@pytest.fixture
def crypt(kit):
    timeline = kit.timeline(5)
    kit.rules.floors.enter(timeline.world, 16)
    kit.open_field(timeline.world)
    timeline.world.player.health.hp = 900
    return timeline


def slay(kit, world, kind, dx=3, dy=0):
    x, y = world.player.position.point
    victim = kit.place(world, kind, (x + dx, y + dy))
    victim.monster.brain.fallen_kind = kind
    kit.rules.combat._death.kill(world, victim, [])
    return victim


@pytest.mark.parametrize(
    ("kind", "rises_as"),
    [
        ("skeleton", "skeleton"),
        ("undead_wolf", "undead_wolf"),
        ("orc_drummer", "raised_orc"),
        ("troll", "raised_troll"),
    ],
)
def test_bodies_rise_once_weaker_and_without_reward(kit, crypt, kind, rises_as):
    world, rules = crypt.world, RemainsRules(kit.rules.monsters)
    body = slay(kit, world, kind)
    assert world.remains() == [body] and body.monster.remains == rises_as
    kills, xp = world.kills, world.player.progression.xp
    assert rules.raise_body(world, body, [])
    assert body.alive and body.monster.kind == rises_as and body.name.startswith("Risen ")
    assert body.health.hp <= body.health.base_max_hp // 2 + 1
    kit.rules.combat._death.kill(world, body, [])
    assert not world.remains()
    assert (world.kills, world.player.progression.xp) == (kills, xp)


def test_a_raised_troll_hits_harder_but_no_longer_heals(kit):
    alive, raised = (kit.rules.monsters.create(k, (1, 1), 1) for k in ("troll", "raised_troll"))
    assert raised.combat.base_attack > alive.combat.base_attack
    assert kit.content.monsters["raised_troll"].regeneration == 0
    assert kit.content.monsters["raised_orc"].behaviours == ()


@pytest.mark.parametrize("kind", ["frost_wraith", "ghoul", "bone_priest", "crypt_guardian"])
def test_some_leave_no_body(kit, crypt, kind):
    slay(kit, crypt.world, kind)
    assert not crypt.world.remains()


def test_the_dungeon_lets_the_dead_rest(kit):
    world = kit.open_field(kit.world(5))
    slay(kit, world, "skeleton")
    assert not world.remains()


def test_walking_into_a_body_breaks_it_and_rewinding_mends_it(kit, crypt):
    slay(kit, crypt.world, "skeleton", dx=2)
    assert kit.step(crypt, "move", 1, 0) is not None
    here = crypt.world.player.position.point
    assert kit.step(crypt, "move", 1, 0) is not None
    assert crypt.world.player.position.point == here and not crypt.world.remains()
    assert kit.step(crypt, "move", 1, 0) is not None
    assert crypt.world.player.position.point != here


def test_a_body_under_somebody_rises_beside_them(kit, crypt):
    world = crypt.world
    body = slay(kit, world, "skeleton")
    blocker = kit.place(world, "skeleton", body.position.point)
    assert RemainsRules(kit.rules.monsters).raise_body(world, body, [])
    assert body.position.distance_to(blocker.position) == 1


def test_bodies_stay_when_the_hero_leaves_the_floor(kit, crypt):
    world = crypt.world
    slay(kit, world, "skeleton")
    kit.rules.floors.enter(world, 17)
    assert not world.remains()
    kit.rules.floors.enter(world, 16)
    assert len(world.remains()) == 1
