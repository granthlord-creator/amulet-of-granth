"""
Classes or Structs:
    None

Purpose:
    This module tests god mode, frozen monster AI and the timeline around debug commands.
    The switches must work in the arena and do nothing in a normal run.
    Rewinding and replaying after debug actions must give the same world as before.

Description:
    A strong monster is spawned next to the player to deal real damage.
    WorldFingerprint compares worlds before and after a rewind and after a full replay.
    Normal worlds come from the GameKit and must refuse every debug record.
"""

from __future__ import annotations

from aog.commands.command_factory import CommandFactory
from aog.content.character_choice import CharacterChoice
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.timeline.world_fingerprint import WorldFingerprint

CHOICE = CharacterChoice("warrior", "human")


def arena(kit):
    return ArenaTimelineFactory(kit.rules).create(7, CHOICE)


def strongest(kit) -> str:
    return max(kit.content.monsters, key=lambda k: kit.content.monsters[k].attack)


def test_god_mode_keeps_the_player_alive(kit):
    tl = arena(kit)
    px, py = tl.world.player.position.point
    kit.step(tl, "debug_spawn", strongest(kit), px + 1, py, 10)
    assert kit.step(tl, "debug_flag", "god", 1) is not None
    tl.world.player.health.hp = 1
    for _ in range(30):
        kit.step(tl, "wait")
    assert tl.world.player.alive and tl.world.player.health.hp >= 1


def test_without_god_mode_the_player_can_die(kit):
    tl = arena(kit)
    px, py = tl.world.player.position.point
    kit.step(tl, "debug_spawn", strongest(kit), px + 1, py, 10)
    tl.world.player.health.hp = 1
    for _ in range(30):
        kit.step(tl, "wait")
    assert not tl.world.player.alive


def test_frozen_ai_monsters_do_nothing(kit):
    tl = arena(kit)
    px, py = tl.world.player.position.point
    kit.step(tl, "debug_spawn", strongest(kit), px + 1, py, 10)
    assert kit.step(tl, "debug_flag", "freeze", 1) is not None
    hp = tl.world.player.health.hp
    for _ in range(10):
        kit.step(tl, "wait")
    assert tl.world.player.health.hp == hp
    assert tl.world.monsters()[0].position.point == (px + 1, py)


def test_debug_commands_are_refused_in_normal_runs(kit):
    tl = kit.timeline(1)
    before = WorldFingerprint.of(tl.world)
    px, py = tl.world.player.position.point
    for record in (
        ["debug_flag", "god", 1],
        ["debug_spawn", "rat", px + 1, py, 1],
        ["debug_give", "iron_greatsword"],
        ["debug_learn", "all"],
        ["debug_restore", "hp"],
    ):
        assert kit.step(tl, *record) is None
    assert WorldFingerprint.of(tl.world) == before and tl.world.debug is None


def test_rewind_after_debug_actions_stays_consistent(kit):
    tl = arena(kit)
    px, py = tl.world.player.position.point
    kit.step(tl, "debug_spawn", "goblin", px + 5, py, 1)
    kit.step(tl, "debug_flag", "freeze", 1)
    before_wait = WorldFingerprint.of(tl.world)
    kit.step(tl, "wait")
    kit.step(tl, "debug_flag", "god", 1)
    kit.step(tl, "debug_give", "iron_greatsword")
    assert tl.rewind(1)
    assert WorldFingerprint.of(tl.world) == before_wait
    assert tl.world.debug.frozen_ai and not tl.world.debug.god_mode
    assert [r[0] for r in tl.records] == ["debug_spawn", "debug_flag"]


def test_replaying_debug_records_rebuilds_the_same_world(kit):
    tl = arena(kit)
    px, py = tl.world.player.position.point
    for record in (
        ["debug_ring", "goblin", 5, 4, 2],
        ["debug_equip", "iron_greatsword", ""],
        ["move", 1, 0],
        ["debug_spawn", "rat", px + 6, py, 1],
        ["wait"],
    ):
        kit.step(tl, *record)
    replay = arena(kit)
    for record in tl.records:
        replay.step(CommandFactory.from_record(record))
    assert WorldFingerprint.of(replay.world) == WorldFingerprint.of(tl.world)
