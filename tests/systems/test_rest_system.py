"""
Classes or Structs:
    None

Purpose:
    This module tests resting for a Dream Sand and the limit on natural healing.
    Waiting must never replace a rest, or the price would mean nothing.
    Saving, loading and rewinding must keep the Sands exact.

Description:
    Most tests drive a real Timeline, because the Timeline charges the Dream Sand.
    Refusals are checked through RestSystem, whose reasons the interface shows.
    The save test rests, writes a record, restores it and compares the worlds.
"""

from __future__ import annotations

import pytest

from aog.commands.command_factory import CommandFactory
from aog.persistence.timeline_serializer import TimelineSerializer
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def tired(kit):
    """A run without monsters, whose hero is hurt and out of mana."""
    timeline = kit.timeline(7)
    kit.clear_monsters(timeline.world)
    timeline.world.player.health.hp = 4
    timeline.world.player.mana.current = 0
    return timeline


def test_rest_recovers_everything_for_one_dream_sand(kit, tired):
    sand = tired.sand
    assert tired.dreams == 1
    assert kit.step(tired, "rest") is not None
    player = tired.world.player
    assert player.health.hp == kit.rules.stats.max_hp(player)
    assert kit.rules.mana.current(player) == kit.rules.mana.max_mana(player)
    assert (tired.dreams, tired.sand) == (0, sand) and tired.world.turn == 1


def test_rest_needs_a_dream_sand(kit, tired):
    tired.dreams = 0
    assert kit.step(tired, "rest") is None
    assert tired.world.player.health.hp == 4
    assert kit.rules.rests.refusal(tired.world, 0) == "No Dream Sand left"


def test_rest_is_refused_when_it_would_be_wasted(kit, tired):
    world, refusal = tired.world, kit.rules.rests.refusal
    assert refusal(world, 3) is None
    world.player.status.poison_turns = 2
    assert "poisoned" in refusal(world, 3)
    world.player.status.poison_turns = 0
    kit.spawn(world, "rat")
    assert "enemy in view" in refusal(world, 3)
    kit.clear_monsters(world)
    kit.rules.rests.recover(world, [])
    assert "need" in refusal(world, 3)


def test_rewinding_a_rest_returns_its_dream_sand(kit, tired):
    sand = tired.sand
    kit.step(tired, "rest")
    kit.step(tired, "wait")
    assert tired.rewind(1) and (tired.sand, tired.dreams) == (sand - 1, 0)
    assert tired.rewind(1) and (tired.sand, tired.dreams) == (sand - 1, 1)
    assert tired.world.player.health.hp == 4


def test_waiting_only_heals_to_half(kit, tired):
    player = tired.world.player
    half = kit.rules.stats.max_hp(player) // 2
    player.health.hp = half - 1
    for _ in range(80):
        kit.step(tired, "wait")
    assert tired.world.player.health.hp == half


def test_a_rest_survives_saving_and_loading(kit):
    """The Alchemist drinks their own poison, so the loaded run can repeat every step."""
    serializer = TimelineSerializer(kit.rules)
    for seed in range(20):
        timeline = kit.timeline(seed, "alchemist")
        bag = timeline.world.player.inventory.cells
        assert kit.step(timeline, "use", bag.index("potion_poison")) is not None
        while timeline.world.player.status.poison:
            kit.step(timeline, "wait")
        if kit.step(timeline, "rest") is not None:
            break
    record = serializer.to_record(timeline)
    assert record.actions[-1] == ("rest",)
    loaded = serializer.restore(record)
    assert loaded.dreams == timeline.dreams == 0
    assert loaded.sand == timeline.sand == timeline.max_sand
    assert WorldFingerprint.of(loaded.world) == WorldFingerprint.of(timeline.world)


def test_a_replayed_rest_ignores_missing_sand(kit, tired):
    tired.dreams = 0
    before = WorldFingerprint.of(tired.world)
    assert tired.step(CommandFactory.from_record(["rest"]), replaying=True) is not None
    assert WorldFingerprint.of(tired.world) != before


def test_new_floors_give_dream_sands_once_and_up_to_two(kit):
    timeline = kit.timeline(3)
    seen = [timeline.dreams]
    for _ in range(3):
        kit.clear_monsters(timeline.world)
        world = timeline.world
        world.player.position.move_to(*world.game_map.stairs_down)
        assert kit.step(timeline, "descend") is not None
        seen.append(timeline.dreams)
    assert seen == [1, 2, 2, 2]
    timeline.dreams = 0
    timeline.rewind()
    kit.step(timeline, "descend")
    assert timeline.dreams == 0
