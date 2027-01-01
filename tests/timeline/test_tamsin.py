"""
Classes or Structs:
    None

Purpose:
    These tests check the one god who remembers turns that never happened.
    Her memory has to survive a rewind, and a saved run has to restore it exactly.
    Her hate depends on two moments, so both outcomes are played.

Description:
    The tests rewind a real Timeline.
    The worlds are open fields, so that damage only comes from the test.
    Replays go through the serializer of the kit.
"""

from __future__ import annotations

from aog.components.faith_component import FaithComponent
from aog.persistence.save_record import SaveRecord
from aog.timeline.world_fingerprint import WorldFingerprint


def believer(kit, favour: int = 30):
    timeline = kit.timeline(5)
    kit.open_field(timeline.world)
    timeline.world.hero.faith = FaithComponent("tamsin", favour)
    timeline.owned_sand = 3
    kit.step(timeline, "wait")
    return timeline


def hurt_turn(kit, timeline, damage: int) -> None:
    kit.step(timeline, "wait")
    timeline.world.hero.health.hp -= damage


def test_rewinding_pleases_her_once_per_row_of_turns(kit):
    timeline = believer(kit)
    hurt_turn(kit, timeline, 4)
    hurt_turn(kit, timeline, 5)
    assert timeline.rewind(2)
    faith = timeline.world.hero.faith
    assert faith.favour == 31 and faith.kept == 9 and faith.vow is not None


def test_making_it_worse_is_what_she_hates(kit):
    for extra, expected in ((3, 6), (0, 31)):
        timeline = believer(kit)
        hurt_turn(kit, timeline, 4)
        timeline.rewind(1)
        timeline.world.hero.health.hp -= 4 + extra
        timeline.world.hero.status.buffs["supper"] = 0
        kit.step(timeline, "wait")
        timeline.world.hero.health.hp = min(timeline.world.hero.health.hp, 99)
        assert timeline.world.hero.faith.favour == expected
        assert timeline.world.hero.faith.vow is None


def test_a_narrow_escape_is_loved(kit):
    timeline = believer(kit)
    hurt_turn(kit, timeline, timeline.world.hero.health.hp - 2)
    timeline.rewind(1)
    assert timeline.world.hero.faith.favour == 33


def test_kept_damage_can_be_given_back(kit):
    timeline = believer(kit)
    hurt_turn(kit, timeline, 9)
    timeline.rewind(1)
    world = timeline.world
    x, y = world.player.position.point
    orc = kit.place(world, "orc", (x + 3, y))
    orc.health.hp = 100
    assert kit.step(timeline, "ability", "give_it_back", x + 3, y) is not None
    assert world.hero.faith.kept == 0 and orc.health.hp == 91


def test_an_angry_tamsin_keeps_a_sand_until_the_next_floor(kit):
    timeline = believer(kit)
    assert timeline.sand == 3
    timeline.world.hero.faith.stuck_floor = 1
    assert timeline.sand == 2
    kit.rules.faith.arrive(timeline.world, first=True)
    assert timeline.sand == 3


def test_a_saved_run_restores_her_memory(kit):
    timeline = kit.timeline(5)
    timeline.world.hero.faith = FaithComponent("tamsin", 30)
    timeline._seal()
    for _ in range(3):
        kit.step(timeline, "wait")
    timeline.rewind(2)
    for _ in range(3):
        kit.step(timeline, "wait")
    timeline.rewind(1)
    text = kit.serializer.to_record(timeline).to_json()
    restored = kit.serializer.restore(SaveRecord.from_json(text))
    assert WorldFingerprint.of(restored.world) == WorldFingerprint.of(timeline.world)
