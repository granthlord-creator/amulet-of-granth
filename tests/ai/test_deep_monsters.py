"""
Classes or Structs:
    None

Purpose:
    This module checks the deadlier monsters of the deep Dungeon.
    Every heavy blow has to leave the player a way out.
    A Bone Knight may rise once, and hitting its bones has to prevent it.

Description:
    Monsters are placed on an open field and act through the real rules.
    Whole turns are played where the timing of a warning matters.
    The last test rewinds every turn of a mixed fight.
"""

from __future__ import annotations

import pytest

from aog.content.character_choice import CharacterChoice
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.systems.bones.constants import BONE_PILE
from aog.systems.bosses.constants import SLAM_ZONE
from aog.systems.charges.constants import CHARGE_KEY
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def field(kit):
    world = kit.open_field(kit.world(7))
    world.player.health.hp = world.player.health.base_max_hp = 900
    return world


def put(kit, world, kind, dx, dy=0):
    px, py = world.player.position.point
    monster = kit.place(world, kind, (px + dx, py + dy))
    monster.awareness.notice((px, py))
    return monster


def wait_for(kit, world, zone):
    for _ in range(6):
        kit.perform(world, "wait")
        if any(z.effect_key == zone for z in world.zones):
            return
    raise AssertionError(f"no {zone} zone appeared")


def gap(world, monster):
    return monster.position.distance_to(world.player.position)


def test_monsters_are_the_same_on_every_floor(kit, field):
    first = put(kit, field, "orc", 3)
    field.floor = 14
    last = put(kit, field, "orc", 5)
    assert first.health == last.health and first.combat == last.combat
    assert first.health.hp == 24


def test_deep_monsters_have_the_planned_numbers(kit, field):
    found = {}
    for n, kind in enumerate(("orc_reaver", "bone_knight", "ogre")):
        monster = put(kit, field, kind, 3 + n)
        stats = monster.combat
        found[kind] = (monster.health.hp, stats.base_attack, stats.base_defense)
    assert found == {
        "orc_reaver": (36, 10, 12),
        "bone_knight": (32, 9, 30),
        "ogre": (70, 14, 8),
    }


def think(kit, world, monster):
    events = []
    kit.rules.time._ai.act(world, monster, events)
    return events


@pytest.mark.parametrize("kind", ["orc_reaver", "goblin_shieldbearer"])
@pytest.mark.parametrize("spot", [(2, 0), (3, 0), (3, 1), (-3, 2), (3, 3)])
def test_a_charge_hits_at_once_from_every_angle(kit, field, kind, spot):
    monster = put(kit, field, kind, *spot)
    think(kit, field, monster)
    assert gap(field, monster) == 1 and field.player.health.hp < 900
    assert monster.position.point != field.player.position.point


def test_a_charge_hits_harder_than_a_blow_and_needs_rest(kit, field):
    reaver = put(kit, field, "orc_reaver", 3)
    think(kit, field, reaver)
    assert CHARGE_KEY in reaver.status.buffs
    lost = 900 - field.player.health.hp
    reaver.position.move_to(reaver.position.x + 2, reaver.position.y)
    think(kit, field, reaver)
    assert gap(field, reaver) == 2 and 900 - field.player.health.hp == lost


def test_nobody_charges_from_farther_away(kit, field):
    reaver = put(kit, field, "orc_reaver", 5)
    think(kit, field, reaver)
    assert gap(field, reaver) == 4 and field.player.health.hp == 900


@pytest.mark.parametrize("stopper", ["rooted", "fear", "blinded"])
def test_a_stopped_reaver_never_charges(kit, field, stopper):
    reaver = put(kit, field, "orc_reaver", 3)
    reaver.status.buffs[stopper] = 5
    think(kit, field, reaver)
    assert field.player.health.hp == 900


def test_a_blocked_way_stops_a_charge(kit, field):
    reaver = put(kit, field, "orc_reaver", 3)
    put(kit, field, "slime", 1)
    think(kit, field, reaver)
    assert field.player.health.hp == 900 and CHARGE_KEY not in reaver.status.buffs


def fell(kit, world, knight):
    knight.health.hp = 0
    events = []
    kit.rules.combat._death.kill(world, knight, events)
    return events


def test_a_bone_knight_rises_once_after_three_turns(kit, field):
    knight = put(kit, field, "bone_knight", 1)
    before = field.player.progression.xp
    fell(kit, field, knight)
    assert knight.alive and knight.monster.kind == BONE_PILE and field.kills == 0
    for _ in range(3):
        kit.perform(field, "wait")
        assert knight.monster.kind == BONE_PILE and field.player.health.hp == 900
    kit.perform(field, "wait")
    assert knight.monster.kind == "bone_knight" and knight.name == "Bone Knight"
    assert knight.health.hp == 16 and field.player.progression.xp == before
    fell(kit, field, knight)
    assert not knight.alive and field.kills == 1


def test_one_hit_ends_the_bones(kit, field):
    knight = put(kit, field, "bone_knight", 1)
    fell(kit, field, knight)
    for _ in range(3):
        if knight.alive:
            kit.perform(field, "move", 1, 0)
    assert not knight.alive and field.kills == 1


def test_bones_stand_up_when_the_floor_is_left(kit):
    world = kit.world(7)
    knight = kit.place(world, "bone_knight", world.monsters()[0].position.point)
    fell(kit, world, knight)
    kit.rules.floors.enter(world, 2)
    kit.rules.floors.enter(world, 1)
    kinds = [m.monster.kind for m in world.monsters()]
    assert "bone_knight" in kinds and BONE_PILE not in kinds


def test_one_step_back_escapes_the_ogre(kit, field):
    ogre = put(kit, field, "ogre", 1)
    wait_for(kit, field, SLAM_ZONE)
    field.player.health.hp = 900
    kit.perform(field, "move", -1, 0)
    assert field.player.health.hp == 900 and gap(field, ogre) == 2


def test_staying_beside_the_ogre_hurts(kit, field):
    put(kit, field, "ogre", 1)
    wait_for(kit, field, SLAM_ZONE)
    field.player.health.hp = 900
    kit.perform(field, "wait")
    assert 900 - field.player.health.hp >= 14


@pytest.mark.parametrize("seed", [3, 4, 5])
def test_fights_with_deep_monsters_rewind_exactly(kit, seed):
    timeline = ArenaTimelineFactory(kit.rules).create(seed, CharacterChoice("warrior"))
    px, py = timeline.world.player.position.point
    for i, kind in enumerate(("bone_knight", "ogre", "orc_reaver", "orc_reaver")):
        assert kit.step(timeline, "debug_spawn", kind, px + 3 + i % 2, py - 2 + i) is not None
    timeline.world.player.health.hp = timeline.world.player.health.base_max_hp = 900
    knight = next(m for m in timeline.world.monsters() if m.monster.kind == "bone_knight")
    fell(kit, timeline.world, knight)
    seen = set()
    for _ in range(20):
        timeline.sand = 3
        before = WorldFingerprint.of(timeline.world)
        kit.step(timeline, "wait")
        assert timeline.rewind()
        assert WorldFingerprint.of(timeline.world) == before
        kit.step(timeline, "wait")
        seen |= {z.effect_key for z in timeline.world.zones}
        seen |= {m.monster.kind for m in timeline.world.monsters()}
        seen |= {key for m in timeline.world.monsters() for key in m.status.buffs}
    assert {CHARGE_KEY, SLAM_ZONE, "bone_knight"} <= seen
