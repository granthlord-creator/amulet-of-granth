"""
Classes or Structs:
    None

Purpose:
    This module tests that a debug arena run starts in a controlled state.
    The arena world must be deterministic, empty of monsters and flagged as a debug world.
    Normal runs must never carry the debug flags.

Description:
    Arena timelines are built with ArenaTimelineFactory from the shared test rules.
    WorldFingerprint compares two builds from the same seed and choice.
    A normal world from the GameKit is checked for the absence of DebugFlags.
"""

from __future__ import annotations

from aog.content.character_choice import CharacterChoice
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.timeline.world_fingerprint import WorldFingerprint


def test_arena_builds_deterministically(kit):
    factory = ArenaTimelineFactory(kit.rules)
    first = factory.create(7, CharacterChoice("rogue", "human"))
    second = factory.create(7, CharacterChoice("rogue", "human"))
    assert WorldFingerprint.of(first.world) == WorldFingerprint.of(second.world)


def test_arena_world_is_empty_lit_and_flagged(kit):
    world = ArenaTimelineFactory(kit.rules).create(7, CharacterChoice("warrior", "human")).world
    assert world.monsters() == [] and world.floor_items == {}
    assert world.floor_state.name == "Debug Arena" and world.game_map.layout == "arena"
    assert world.debug is not None and not world.debug.god_mode and not world.debug.frozen_ai
    assert world.player.health.hp == kit.rules.stats.max_hp(world.player)
    assert 150 < world.visible.sum() < 300


def test_normal_runs_have_no_debug_flags(kit):
    assert kit.world(1).debug is None
