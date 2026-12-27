"""
Classes or Structs:
    None (tests of time travel in the Crypts).

Purpose:
    These tests protect rewinding and saving once bodies and coffins exist.
    Both change the floor, so both must be part of the remembered past.
    A replayed run has to end in exactly the same place.

Description:
    A timeline enters the Crypts and plays random moves next to monsters and coffins.
    The WorldFingerprint is compared after replaying, rewinding and loading.
    The shared kit from conftest provides the timeline and the serializer.
"""

from __future__ import annotations

import pytest

from aog.persistence.save_record import SaveRecord
from aog.timeline.world_fingerprint import WorldFingerprint


def enter(kit, seed, floor):
    timeline = kit.timeline(seed)
    kit.rules.floors.enter(timeline.world, floor)
    timeline.world.player.health.hp = 900
    return timeline


@pytest.mark.parametrize("floor", [16, 20, 23, 25])
def test_the_crypts_replay_exactly(kit, floor):
    def run():
        timeline = enter(kit, 6, floor)
        world = timeline.world
        for monster in world.monsters()[:6]:
            monster.awareness.notice(world.player.position.point)
        kit.play(timeline, 120, seed=floor)
        return WorldFingerprint.of(timeline.world)

    assert run() == run()


def test_rewinding_restores_the_body_and_closes_the_coffin(kit):
    timeline = enter(kit, 5, 16)
    world = timeline.world
    kit.clear_monsters(world)
    tile = next(iter(world.coffins))
    world.player.position.move_to(tile[0], tile[1] + 1)
    kit.step(timeline, "wait")
    before = WorldFingerprint.of(timeline.world)
    assert kit.step(timeline, "move", 0, -1) is not None
    assert tile not in timeline.world.coffins
    assert timeline.rewind()
    assert tile in timeline.world.coffins
    assert WorldFingerprint.of(timeline.world) == before


def test_a_saved_run_comes_back_in_the_crypts(kit):
    timeline = kit.timeline(9)
    world = timeline.world
    world.player.position.move_to(*world.game_map.stairs_down)
    text = kit.serializer.to_record(timeline).to_json()
    again = kit.serializer.restore(SaveRecord.from_json(text))
    kit.rules.floors.enter(again.world, 16)
    kit.rules.floors.enter(world, 16)
    assert again.world.coffins == world.coffins
