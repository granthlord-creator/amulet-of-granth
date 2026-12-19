"""
Classes or Structs:
    None

Purpose:
    This module tests the debug commands that spawn and clear monsters.
    A spawn must put the chosen monster on exactly the chosen tile.
    Invalid tiles must be refused without changing the world.

Description:
    Commands are rebuilt from debug_ records and stepped through an arena Timeline.
    Spawned monsters are found by tile with World.blocker_at.
    Clearing is checked to give no experience to the player.
"""

from __future__ import annotations

from aog.content.character_choice import CharacterChoice
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.timeline.world_fingerprint import WorldFingerprint


def arena(kit):
    return ArenaTimelineFactory(kit.rules).create(7, CharacterChoice("warrior", "human"))


def test_spawn_places_the_right_monster_on_the_tile(kit):
    tl = arena(kit)
    kind = sorted(kit.content.monsters)[0]
    px, py = tl.world.player.position.point
    turn = tl.world.turn
    assert kit.step(tl, "debug_spawn", kind, px + 4, py, 3) is not None
    monster = tl.world.blocker_at(px + 4, py)
    assert monster is not None and monster.monster.kind == kind
    assert tl.world.turn == turn and tl.history[-1].to_record()[0] == "debug_spawn"


def test_spawn_refuses_walls_occupied_tiles_and_unknown_kinds(kit):
    tl = arena(kit)
    px, py = tl.world.player.position.point
    before = WorldFingerprint.of(tl.world)
    assert kit.step(tl, "debug_spawn", "rat", 0, 0, 1) is None
    assert kit.step(tl, "debug_spawn", "rat", px, py, 1) is None
    assert kit.step(tl, "debug_spawn", "no_such_monster", px + 2, py, 1) is None
    assert WorldFingerprint.of(tl.world) == before and tl.history == []


def test_ring_and_clear(kit):
    tl = arena(kit)
    assert kit.step(tl, "debug_ring", "goblin", 8, 3, 1) is not None
    monsters = tl.world.monsters()
    player = tl.world.player.position
    assert len(monsters) == 8
    assert all(m.position.distance_to(player) == 3 for m in monsters)
    xp = tl.world.player.progression.xp
    assert kit.step(tl, "debug_clear") is not None
    assert tl.world.monsters() == [] and tl.world.player.progression.xp == xp
