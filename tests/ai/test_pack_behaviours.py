"""
Classes or Structs:
    None

Purpose:
    This module tests the monsters that need each other: shieldbearers, drummers and thieves.
    It also covers the troll, whose healing has to be answered with fire.
    Every rule here is something the player is told and must be able to rely on.

Description:
    Scenes are open fields with hand-placed monsters, and time passes through real commands.
    Thieves run on real floors, because they need stairs and a floor below.
    The replay test compares world fingerprints after rewinding every turn of a mixed fight.
"""

from __future__ import annotations

import pytest

from aog.ai.monster_brain import MonsterBrain
from aog.content.character_choice import CharacterChoice
from aog.content.constants import GUARDING, SLEEPING
from aog.core.directions import in_front, toward
from aog.ecs.state_copier import StateCopier
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.systems.shield_rules import ShieldRules
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def field(kit):
    world = kit.open_field(kit.world(7))
    world.player.health.hp = world.player.health.base_max_hp = 900
    return world


def put(kit, world, kind, dx, dy=0, aware=True):
    px, py = world.player.position.point
    monster = kit.place(world, kind, (px + dx, py + dy))
    if aware:
        monster.awareness.notice((px, py))
    return monster


def act(kit, world, monster):
    events = []
    rules = kit.rules
    brain = MonsterBrain(rules.combat, rules.spells, rules.zones, rules.monsters, rules.projectiles)
    brain.act(world, monster, events)
    return events


def test_directions_round_to_the_nearest_neighbour():
    assert toward((0, 0), (5, 1)) == (1, 0) and toward((0, 0), (-4, -3)) == (-1, -1)
    assert in_front((0, 0), (1, 0), (1, 1)) and not in_front((0, 0), (1, 0), (0, 1))


def test_a_shield_halves_front_blows_but_not_flanks_or_surprises(kit, field):
    bearer = put(kit, field, "goblin_shieldbearer", 1)
    bearer.monster.brain.facing = (-1, 0)
    hero = field.player
    assert ShieldRules.soften(field, hero, bearer, 10, []) == 5
    bearer.monster.brain.facing = (0, 1)
    assert ShieldRules.soften(field, hero, bearer, 10, []) == 10
    bearer.monster.brain.facing = (-1, 0)
    bearer.status.buffs["frozen"] = 2
    assert ShieldRules.soften(field, hero, bearer, 10, []) == 10
    bearer.status.buffs.clear()
    bearer.awareness.forget()
    assert ShieldRules.soften(field, hero, bearer, 10, []) == 10


def test_a_flanked_shield_turns_only_after_two_more_actions(kit, field):
    bearer = put(kit, field, "goblin_shieldbearer", 1)
    bearer.monster.brain.facing = (0, 1)
    sides = []
    for _ in range(3):
        act(kit, field, bearer)
        sides.append(ShieldRules.covers(field, field.player, bearer))
    assert sides == [False, False, True]


def test_a_shieldbearer_takes_its_post_in_front_of_an_archer(kit, field):
    put(kit, field, "goblin_archer", 6)
    bearer = put(kit, field, "goblin_shieldbearer", 7, 1)
    px, py = field.player.position.point
    for _ in range(6):
        act(kit, field, bearer)
    assert bearer.position.point == (px + 5, py)
    assert ShieldRules.covers(field, field.player, bearer)


def test_drums_speed_friends_up_until_the_drummer_is_stopped(kit, field):
    orc, drummer = put(kit, field, "orc", 5), put(kit, field, "orc_drummer", 7)
    normal = kit.rules.stats.speed(orc)
    act(kit, field, drummer)
    assert drummer.monster.brain.drumming and kit.rules.stats.speed(orc) == normal
    act(kit, field, drummer)
    assert kit.rules.stats.speed(orc) == normal * 130 // 100
    kit.rules.afflictions.apply_condition(drummer, "frozen", 3, [])
    assert not drummer.monster.brain.drumming
    for _ in range(4):
        kit.rules.status.tick(field, [])
    assert kit.rules.stats.speed(orc) == normal


def test_the_drum_wakes_sleepers_and_a_lone_drummer_fights(kit, field):
    orc, drummer = put(kit, field, "orc", 5), put(kit, field, "orc_drummer", 7)
    sleeper = put(kit, field, "goblin", 9, aware=False)
    sleeper.monster.pastime.kind = SLEEPING
    act(kit, field, drummer)
    act(kit, field, drummer)
    assert sleeper.awareness.aware
    orc.alive = sleeper.alive = False
    act(kit, field, drummer)
    assert not drummer.monster.brain.drumming


def test_trolls_heal_unless_they_burn(kit, field):
    troll = put(kit, field, "troll", 5)
    status = kit.rules.status

    def healed():
        troll.health.hp = 10
        status.tick(field, [])
        return troll.health.hp - 10

    assert healed() == 3
    troll.status.bleed = 1
    assert healed() == 1
    troll.status.bleed = 0
    kit.rules.afflictions.apply_dot(troll, "burn", 1, 5, [])
    assert healed() == -1
    troll.status.dots.clear()
    troll.status.buffs["scorched"] = 3
    assert healed() == 0
    troll.status.buffs.clear()
    troll.health.hp = troll.health.base_max_hp
    status.tick(field, [])
    assert troll.health.hp == troll.health.base_max_hp


def robbed(kit, seed=3):
    """A real floor where a thief next to the hero has just stolen the only item."""
    world = kit.world(seed)
    kit.clear_monsters(world)
    world.player.health.hp = world.player.health.base_max_hp = 900
    cells = world.player.inventory.cells
    cells[:] = [None] * len(cells)
    cells[4] = "rusty_sword+1"
    thief = kit.spawn(world, "goblin_pickpocket")
    thief.awareness.notice(world.player.position.point)
    for _ in range(60):
        act(kit, world, thief)
        if thief.monster.carried:
            return world, thief
    raise AssertionError("nothing was ever stolen")


def test_a_thief_takes_bag_items_only_and_slows_down(kit):
    world, thief = robbed(kit)
    assert thief.monster.carried == "rusty_sword+1"
    assert world.player.inventory.count() == 0
    assert any(world.player.equipment.slots.values())
    assert kit.rules.stats.speed(thief) == 8


def test_killing_a_thief_returns_the_item(kit):
    world, thief = robbed(kit)
    world.floor_items.clear()
    kit.rules.combat.spell_hit(world, world.player, thief, 999, [])
    assert not thief.alive and "rusty_sword+1" in world.floor_items.values()


def test_an_escaped_thief_waits_below_with_the_loot(kit):
    world, thief = robbed(kit)
    old = world.floors[2]
    count = len(old.monsters)
    for _ in range(400):
        act(kit, world, thief)
        if not thief.alive:
            break
    assert not thief.alive and world.kills == 0
    assert len(old.monsters) == count, "rewind snapshots share the old floor"
    twin = world.floors[2].monsters[-1]
    assert twin.monster.carried == "rusty_sword+1" and not twin.awareness.aware
    assert twin.monster.pastime.kind == GUARDING
    assert len({m.eid for m in world.floors[2].monsters}) == count + 1
    kit.rules.floors.enter(world, 2)
    assert world.entity(twin.eid).monster.carried == "rusty_sword+1"


def test_a_thief_with_nowhere_to_run_fights(kit, field):
    field.floors = {field.floor: field.floors[field.floor]}
    thief = put(kit, field, "goblin_pickpocket", 1)
    thief.monster.carried = "rusty_sword"
    before = field.player.health.hp
    for _ in range(30):
        act(kit, field, thief)
    assert field.player.health.hp < before
    assert StateCopier.copy(thief).monster.carried == "rusty_sword"


@pytest.mark.parametrize("seed", range(3))
def test_a_mixed_fight_rewinds_exactly(kit, seed):
    timeline = ArenaTimelineFactory(kit.rules).create(seed, CharacterChoice("rogue"))
    timeline.world.player.health.hp = timeline.world.player.health.base_max_hp = 400
    px, py = timeline.world.player.position.point
    kinds = ("goblin_shieldbearer", "goblin_archer", "orc", "orc_drummer", "troll")
    for i, kind in enumerate((*kinds, "goblin_pickpocket")):
        assert kit.step(timeline, "debug_spawn", kind, px + 3 + i % 2, py - 3 + i) is not None
    for _ in range(20):
        timeline.sand = 3
        before = WorldFingerprint.of(timeline.world)
        kit.step(timeline, "wait")
        assert timeline.rewind()
        assert WorldFingerprint.of(timeline.world) == before
        kit.step(timeline, "wait")
