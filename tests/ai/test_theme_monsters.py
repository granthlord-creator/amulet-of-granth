"""
Classes or Structs:
    None

Purpose:
    This module checks the five monsters that belong to the themed floors.
    Each of them asks the hero for a decision, and these tests hold that decision open.
    Helpers must stop helping when their friends or their bodies are gone.

Description:
    The tests put single monsters on an open field and let the MonsterBrain act for them.
    Bodies come from the real DeathSystem, so remains and rewards follow the normal rules.
    Webs and twins have their own test modules beside their rules.
"""

from __future__ import annotations

import pytest

from aog.systems.crafts.constants import WEB
from aog.systems.crafts.foe_strength import FoeStrength


@pytest.fixture
def field(kit):
    world = kit.world(5)
    kit.rules.floors.enter(world, 16)
    kit.open_field(world)
    world.player.health.hp = world.player.health.base_max_hp = 900
    return world


def put(kit, world, kind, dx, dy=0):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.awareness.notice((x, y))
    return monster


def act(kit, world, monster):
    events = []
    kit.rules.time._ai.act(world, monster, events)
    return events


def test_a_netter_holds_back_only_with_friends(kit, field):
    hero = field.player.position
    netter = put(kit, field, "orc_netter", 4)
    friend = put(kit, field, "orc", 4, 1)
    act(kit, field, netter)
    assert field.projectiles
    act(kit, field, netter)
    assert netter.position.distance_to(hero) >= 3
    friend.alive = False
    for _ in range(5):
        act(kit, field, netter)
    assert netter.position.distance_to(hero) == 1


def test_a_net_holds_the_hero_for_two_turns(kit, field):
    netter = put(kit, field, "orc_netter", 5)
    spell = kit.rules.spells.get("orc_net")
    for _ in range(20):
        spell.cast(field, netter, field.player.position.point, [])
        for missile in field.projectiles:
            missile.held = False
        for _ in range(8):
            kit.rules.time._projectiles.advance(field, 100, [])
        if "rooted" in field.player.status.buffs:
            break
    assert field.player.status.buffs["rooted"] == 2


def test_a_spider_webs_the_way_and_then_attacks(kit, field):
    spider = put(kit, field, "cave_spider", 5)
    act(kit, field, spider)
    webs = [z for z in field.zones if z.effect_key == WEB]
    assert len(webs) == 1 and 1 <= len(webs[0].tiles) <= 3
    assert field.player.position.point not in webs[0].tiles
    act(kit, field, spider)
    assert len([z for z in field.zones if z.effect_key == WEB]) == 1
    assert spider.position.distance_to(field.player.position) == 4


def test_a_mourner_strengthens_the_dead_and_only_the_dead(kit, field):
    mourner = put(kit, field, "mourner", 6)
    dead, far = put(kit, field, "skeleton", 4), put(kit, field, "skeleton", -6)
    orc = put(kit, field, "orc", 5, 1)
    act(kit, field, mourner)
    assert "mourned" in dead.status.buffs
    assert "mourned" not in far.status.buffs and "mourned" not in orc.status.buffs
    assert FoeStrength.soften(dead, 100) == 125 and FoeStrength.soften(far, 100) == 100


def test_a_mourner_runs_and_never_strikes(kit, field):
    mourner, health = put(kit, field, "mourner", 2), field.player.health.hp
    act(kit, field, mourner)
    assert mourner.position.distance_to(field.player.position) == 3
    for condition in ("rooted", "blinded", "goaded"):
        mourner.position.move_to(field.player.position.x + 1, field.player.position.y)
        mourner.status.buffs = {condition: 3}
        act(kit, field, mourner)
    assert field.player.health.hp == health


def test_a_collector_grows_with_each_body_up_to_three(kit, field):
    collector = put(kit, field, "bone_collector", 5)
    health, attack = collector.health.base_max_hp, collector.combat.base_attack
    for meals in range(1, 5):
        x, y = collector.position.point
        body = kit.place(field, "skeleton", (x + 1, y))
        kit.rules.combat._death.kill(field, body, [])
        act(kit, field, collector)
        assert bool(body.monster.remains) == (meals > 3)
        assert collector.combat.base_attack == attack + 2 * min(meals, 3)
    assert abs(collector.health.base_max_hp - health * 1.75) <= 3


def test_beside_the_hero_a_collector_only_eats_what_is_in_reach(kit, field):
    collector = put(kit, field, "bone_collector", 1)
    far, near = put(kit, field, "skeleton", 4), put(kit, field, "skeleton", 2)
    kit.rules.combat._death.kill(field, far, [])
    place = collector.position.point
    act(kit, field, collector)
    assert far.monster.remains and collector.position.point == place
    kit.rules.combat._death.kill(field, near, [])
    act(kit, field, collector)
    assert not near.monster.remains and collector.monster.brain.meals == 1
