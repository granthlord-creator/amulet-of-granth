"""
Classes or Structs:
    None

Purpose:
    This module tests that a save opens at its checkpoint and still gives the exact run.
    A long run must not be replayed from the start, or loading would take half a minute.
    Whatever is wrong with a checkpoint, the full replay has to step in.


Description:
    Runs are played with random moves, rewinds and Echoes, saved to JSON and restored.
    Fingerprints are compared at once, after rewinding and after playing on.
    A blocked new_timeline method proves that nothing was replayed from the seed.
"""

from __future__ import annotations

import base64
import pickle
import random
import zlib
from dataclasses import replace
from io import BytesIO

import pytest

from aog.commands.command_factory import CommandFactory
from aog.commands.use_portal_command import UsePortalCommand
from aog.commands.wait_command import WaitCommand
from aog.content.places import TEMPLE
from aog.persistence.save_record import SaveRecord
from aog.persistence.world_codec import WorldCodec, _WorldUnpickler
from aog.timeline.timeline import MAX_SNAPSHOTS
from aog.timeline.world_fingerprint import WorldFingerprint


DIRECTIONS = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]


def saved(kit, timeline):
    return SaveRecord.from_json(kit.serializer.to_record(timeline).to_json())


def same(one, other):
    return WorldFingerprint.of(one.world) == WorldFingerprint.of(other.world)


@pytest.fixture
def no_replay(kit, monkeypatch):
    def refuse(*args):
        raise AssertionError("the run was replayed from the start")

    return lambda: monkeypatch.setattr(kit.serializer, "new_timeline", refuse)


def wander(timeline, steps, seed):
    """Random moves with a few rewinds and free actions in between."""
    dice = random.Random(seed)
    for _ in range(steps):
        roll = dice.random()
        if roll < 0.04 and timeline.undoable_turns():
            timeline.undo_turns(dice.randint(1, 3))
        elif roll < 0.08:
            timeline.step(CommandFactory.from_record(["sort_bag"]))
        else:
            timeline.step(CommandFactory.from_record(["move", *dice.choice(DIRECTIONS)]))


@pytest.mark.parametrize("steps", [0, 5, 160, 320])
@pytest.mark.parametrize("klass", ["warrior", "elementalist"])
def test_a_run_opens_at_its_checkpoint(kit, no_replay, klass, steps):
    timeline = kit.timeline(5, klass)
    kit.clear_monsters(timeline.world)
    wander(timeline, steps, steps)
    record = saved(kit, timeline)
    no_replay()
    again = kit.serializer.restore(record)
    assert same(again, timeline)
    assert again.journal == [list(a) for a in timeline.journal]
    assert again.records == timeline.records
    assert again.undoable_turns() == timeline.undoable_turns()


def test_loading_replays_only_what_can_be_rewound(kit, no_replay):
    timeline = kit.timeline(6)
    kit.clear_monsters(timeline.world)
    for _ in range(MAX_SNAPSHOTS + 60):
        kit.step(timeline, "wait")
    record = saved(kit, timeline)
    assert record.checkpoint.position == 60
    no_replay()
    again = kit.serializer.restore(record)
    assert same(again, timeline) and again.undoable_turns() == MAX_SNAPSHOTS


def test_rewinds_echoes_and_the_future_stay_the_same(kit, no_replay):
    timeline = kit.timeline(8)
    kit.play(timeline, 130)
    if not timeline.world.player.alive:
        pytest.fail("pick a kinder seed")
    timeline.undo_turns(3)
    record = saved(kit, timeline)
    no_replay()
    again = kit.serializer.restore(record)
    assert same(again, timeline)
    assert again.echo_turns == timeline.echo_turns > 0
    for run in (timeline, again):
        kit.step(run, "wait")
    assert timeline.world.echo is not None and same(again, timeline)
    for run in (timeline, again):
        run.undo_turns(40)
        kit.play(run, 30, seed=4)
    assert same(again, timeline)
    assert again.journal == timeline.journal


def test_a_waiting_echo_at_the_checkpoint_itself_is_kept(kit, no_replay):
    timeline = kit.timeline(8)
    kit.clear_monsters(timeline.world)
    for _ in range(4):
        kit.step(timeline, "wait")
    timeline.undo_turns(4)
    assert timeline.undoable_turns() == 0 and timeline.echo_turns == 4
    record = saved(kit, timeline)
    no_replay()
    again = kit.serializer.restore(record)
    assert again.echo_turns == 4 and same(again, timeline)


@pytest.mark.parametrize("damage", ["data", "shape", "missing", "position"])
def test_a_bad_checkpoint_falls_back_to_the_replay(kit, damage):
    timeline = kit.timeline(5)
    kit.play(timeline, 150)
    record = saved(kit, timeline)
    broken = {
        "data": replace(record.checkpoint, data="AAAA"),
        "shape": replace(record.checkpoint, shape=record.checkpoint.shape ^ 1),
        "missing": None,
        "position": replace(record.checkpoint, position=0),
    }[damage]
    again = kit.serializer.restore(replace(record, checkpoint=broken))
    assert same(again, timeline) and again.sand == timeline.sand


def test_foreign_code_in_a_save_is_refused(kit):
    class Trap:
        def __reduce__(self):
            return (print, ("this must never run",))

    timeline = kit.timeline(5)
    record = saved(kit, timeline)
    data = base64.b64encode(zlib.compress(pickle.dumps((Trap(), ())))).decode()
    with pytest.raises(pickle.UnpicklingError):
        WorldCodec.decode(replace(record.checkpoint, data=data), kit.content)


@pytest.mark.parametrize(
    "module, name",
    [
        ("os", "system"),
        ("builtins", "eval"),
        ("aog.ecs.world", "np"),
        ("aog.ecs.world", "random.Random"),
        ("aog.persistence.save_repository", "SaveRepository"),
    ],
)
def test_only_plain_game_data_may_be_unpacked(kit, module, name):
    with pytest.raises(pickle.UnpicklingError):
        _WorldUnpickler(BytesIO(), kit.content).find_class(module, name)


def test_a_run_can_be_saved_in_the_temple(kit, no_replay):
    timeline = kit.timeline(9)
    for monster in timeline.world.monsters():
        monster.alive = False
    timeline.world.portals[timeline.world.player.position.point] = TEMPLE
    assert timeline.step(UsePortalCommand()) is not None
    for _ in range(MAX_SNAPSHOTS + 3):
        assert timeline.step(WaitCommand()) is not None
    no_replay()
    again = kit.serializer.restore(saved(kit, timeline))
    assert again.world.in_temple and same(again, timeline)
    assert again.step(UsePortalCommand()) is not None and again.world.floor == 1
