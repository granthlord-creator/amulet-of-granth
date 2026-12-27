"""
Classes or Structs:
    None

Purpose:
    This module tests that world snapshots are complete, separate and cheap.
    A snapshot that shares live state would corrupt rewinding.
    Snapshots that pile up forever made long runs stutter, so their number is checked too.

Description:
    Clones are compared by WorldFingerprint before and after the original world moves on.
    A walk over every reachable object proves that no changeable object is shared.
    Floors are left and entered again to check that stored floors are replaced, not changed.
"""

from __future__ import annotations

from aog.ecs.floor_state import FloorState
from aog.timeline.timeline import MAX_SNAPSHOTS
from aog.timeline.world_fingerprint import WorldFingerprint


def changeable(value, found: dict[int, object]) -> dict[int, object]:
    """Every list, dict, set and state object below value, by identity."""
    if isinstance(value, (int, str, float, bool, tuple, type(None), FloorState)):
        return found
    if hasattr(type(value), "__deepcopy__") and not isinstance(value, (list, dict, set)):
        return found
    found[id(value)] = value
    if isinstance(value, dict):
        children = list(value.values())
    elif isinstance(value, (list, set)):
        children = list(value)
    else:
        names = getattr(type(value), "__slots__", None) or getattr(value, "__dict__", {})
        children = [getattr(value, name) for name in names]
    for child in children:
        changeable(child, found)
    return found


def test_clone_shares_nothing_that_can_change(kit):
    timeline = kit.timeline(1, "blood_warlock", "vampire")
    kit.play(timeline, 40)
    world = timeline.world
    assert world.hero.alive, "pick a seed on which the hero survives"
    twin = world.clone()
    assert WorldFingerprint.of(twin) == WorldFingerprint.of(world)
    assert not changeable(world, {}).keys() & changeable(twin, {}).keys()
    before = WorldFingerprint.of(twin)
    kit.play(timeline, 30, seed=2)
    assert WorldFingerprint.of(twin) == before != WorldFingerprint.of(timeline.world)


def test_snapshot_survives_leaving_and_reentering_floors(kit):
    world = kit.world(4, "rogue")
    first = world.monsters()[0]
    first.health.hp = 1
    twin = world.clone()
    kit.rules.floors.enter(world, 2)
    stored = world.clone()
    before = WorldFingerprint.of(stored)
    kit.rules.floors.enter(world, 1, arriving_from_below=True)
    assert world.monsters()[0].health.hp == 1
    world.monsters()[0].health.hp = 77
    world.floor_items.clear()
    assert WorldFingerprint.of(stored) == before
    assert twin.floor == 1 and twin.monsters()[0].health.hp == 1


def test_only_recent_turns_keep_a_snapshot(kit):
    timeline = kit.timeline(4)
    kit.clear_monsters(timeline.world)
    for _ in range(MAX_SNAPSHOTS + 30):
        assert kit.step(timeline, "wait") is not None
    assert timeline.undoable_turns() == MAX_SNAPSHOTS
    assert sum(command._memento is not None for command in timeline.history) == MAX_SNAPSHOTS
    turn = timeline.world.turn
    assert timeline.rewind(2) and timeline.world.turn == turn - 2
    assert len(timeline.history) == MAX_SNAPSHOTS + 28
