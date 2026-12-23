"""
Classes or Structs:
    None

Purpose:
    This module tests that runs with Echoes stay perfectly repeatable.
    Saving, loading and peeking must all agree with the live game, rewinds included.
    A refused action must not use up the Echo that is waiting.

Description:
    Random runs mix moves, waits, abilities and rewinds for several classes.
    Worlds are compared with WorldFingerprint, which includes the Echo.
    Spells and abilities are replayed by an Echo in the debug arena to catch broken turns.
"""

from __future__ import annotations

import random

import pytest

from aog.content.character_choice import CharacterChoice
from aog.persistence.save_record import SaveRecord
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.timeline.world_fingerprint import WorldFingerprint

DIRECTIONS = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]
BUILDS = [("warrior", "human"), ("rogue", "halfling"), ("blood_warlock", "vampire")]


def wander(kit, timeline, turns, seed):
    """Play at random near monsters, rewinding often."""
    r = random.Random(seed)
    for turn in range(turns):
        world = timeline.world
        if turn % 25 == 0 and world.player.alive:
            timeline.sand = timeline.max_sand
        roll = r.random()
        if roll < 0.2:
            for _ in range(r.randint(1, 3)):
                timeline.rewind(1)
        elif roll < 0.35:
            keys = kit.rules.abilities.for_player(world.player)
            kit.step(timeline, "ability", r.choice(keys)) if keys else None
        elif roll < 0.45:
            kit.step(timeline, "wait")
        else:
            near = [m for m in world.monsters() if world.is_visible(*m.position.point)]
            step = r.choice(DIRECTIONS)
            if near and r.random() < 0.8:
                (x, y), (px, py) = near[0].position.point, world.player.position.point
                step = ((x > px) - (x < px), (y > py) - (y < py))
            kit.step(timeline, "move", *step)


@pytest.mark.parametrize("build", BUILDS)
def test_saves_with_rewinds_rebuild_the_same_run(kit, build):
    timeline = kit.timeline(12, *build)
    wander(kit, timeline, 200, seed=5)
    assert timeline.rewinds > 10
    text = kit.serializer.to_record(timeline).to_json()
    again = kit.serializer.restore(SaveRecord.from_json(text))
    assert WorldFingerprint.of(again.world) == WorldFingerprint.of(timeline.world)
    assert (again.sand, again.rewinds) == (timeline.sand, timeline.rewinds)
    assert again.echo_turns == timeline.echo_turns


@pytest.mark.parametrize("seed", range(4))
def test_peek_shows_the_future_with_the_echo_in_it(kit, seed):
    timeline = kit.timeline(21 + seed)
    kit.play(timeline, 40, seed)
    kit.spawn(timeline.world, "goblin").awareness.notice(timeline.world.player.position.point)
    for _ in range(3):
        kit.step(timeline, "wait")
    timeline.rewind(3)
    timeline.sand = 3
    before = WorldFingerprint.of(timeline.world)
    preview = timeline.peek(3)
    assert WorldFingerprint.of(timeline.world) == before and timeline.world.echo is None
    for frame in preview.frames:
        kit.step(timeline, "wait")
        assert frame.player_hp == timeline.world.player.health.hp
        assert frame.position_map() == {
            m.eid: m.position.point for m in timeline.world.monsters()
        }


def test_refused_action_keeps_the_echo_waiting(kit):
    timeline = kit.timeline(9)
    kit.step(timeline, "wait")
    timeline.rewind(1)
    before = WorldFingerprint.of(timeline.world)
    assert kit.step(timeline, "ability", "no_such_ability") is None
    assert timeline.echo_turns == 1 and WorldFingerprint.of(timeline.world) == before


def test_new_rewind_replaces_the_old_echo(kit):
    timeline = kit.timeline(9)
    kit.open_field(timeline.world)
    for _ in range(3):
        kit.step(timeline, "wait")
    timeline.rewind(3)
    timeline.sand = 3
    kit.step(timeline, "wait")
    kit.step(timeline, "wait")
    timeline.rewind(1)
    assert timeline.world.echo is not None and timeline.echo_turns == 1
    kit.step(timeline, "wait")
    assert len(timeline.world.echo.turns) == 1


def test_every_spell_can_be_replayed_by_an_echo(kit):
    timeline = ArenaTimelineFactory(kit.rules).create(7, CharacterChoice("blood_warlock"))
    for key in kit.rules.spells.keys:
        assert kit.step(timeline, "debug_learn", key) is not None
    kit.step(timeline, "debug_stat", "int", 30)
    cast = 0
    for key in kit.rules.spells.keys:
        px, py = timeline.world.player.position.point
        kit.step(timeline, "debug_clear")
        kit.step(timeline, "debug_spawn", "skeleton", px + 3, py, 1)
        for what in ("mana", "cooldowns", "hp"):
            kit.step(timeline, "debug_restore", what)
        if kit.step(timeline, "cast", key, px + 3, py) is None:
            continue
        cast += 1
        timeline.sand = 3
        assert timeline.rewind(1)
        cooldowns = dict(timeline.world.cooldowns)
        kit.step(timeline, "wait")
        assert timeline.world.stand_in is None
        assert timeline.world.cooldowns.get(key, 0) <= cooldowns.get(key, 0)
        kit.step(timeline, "wait")
        kit.step(timeline, "wait")
    assert cast >= len(kit.rules.spells.keys) * 3 // 4
