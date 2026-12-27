"""
Classes or Structs:
    None (test module).

Purpose:
    These tests check the waves of cold that a Bone Priest sends out.
    A hero must always get a warning and must always have a way around the cold.
    The waves have to end with the priest and to follow the same path in every copy of the world.

Description:
    The shape is tested on its own, and the rest in an open field with one priest.
    The priest may walk away after its spell, but the waves stay where they started.
    Waiting moves the waves by one step a turn.
"""

from __future__ import annotations

import pytest

from aog.systems.cold_wave.constants import COLD_ZONE, WAVE_LAST_STEP, WAVE_REACH, WAVE_TURNS
from aog.systems.cold_wave.spiral_shape import SpiralShape
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def field(kit):
    world = kit.world(5)
    kit.rules.floors.enter(world, 16)
    kit.open_field(world)
    world.player.health.hp = 900
    return world


def priest_at(kit, world, distance: int):
    x, y = world.player.position.point
    priest = kit.place(world, "bone_priest", (x + distance, y))
    priest.awareness.notice((x, y))
    return priest


def cold(world):
    return next((z for z in world.zones if z.effect_key == COLD_ZONE), None)


def wait_for_cold(kit, world):
    for _ in range(6):
        kit.perform(world, "wait")
        if cold(world) is not None:
            return cold(world)
    raise AssertionError("no cold")


def test_most_tiles_stay_free_at_every_step():
    whole = (2 * WAVE_REACH + 1) ** 2
    for step in range(1, WAVE_LAST_STEP + 1):
        assert 0 < len(SpiralShape.arm(step)) < whole / 3, step
    assert not SpiralShape.arm(0) and not SpiralShape.arm(WAVE_LAST_STEP + 1)


def test_the_cold_passes_every_tile_and_never_stays_for_long():
    steps = [set(SpiralShape.arm(step)) for step in range(1, WAVE_LAST_STEP + 1)]
    for tile in {(1, 0), (0, 2), (-3, 1), (2, -4), (-4, -4)}:
        hits = [tile in arm for arm in steps]
        assert 1 <= sum(hits) <= 3, tile
        assert not any(a and b for a, b in zip(hits, hits[1:])), tile


def test_the_first_step_only_warns(kit, field):
    priest_at(kit, field, 2)
    health = field.player.health.hp
    zone = wait_for_cold(kit, field)
    assert zone.data["step"] == 1 and field.player.health.hp == health
    x, y = zone.data["x"], zone.data["y"]
    assert zone.tiles == SpiralShape.tiles(field.game_map, (x, y), 1)


def test_a_marked_tile_hurts_and_slows_and_a_free_one_does_not(kit, field):
    priest_at(kit, field, 4)
    zone = wait_for_cold(kit, field)
    hits = 0
    while cold(field) is not None:
        marked, health = zone.covers(field.player.position.point), field.player.health.hp
        kit.perform(field, "wait")
        assert (field.player.health.hp < health) == marked
        if marked:
            assert "sloth" in field.player.status.buffs
            hits += 1
    assert 1 <= hits <= 3 and zone.data["step"] == WAVE_TURNS


def test_the_cold_ends_with_the_priest(kit, field):
    priest = priest_at(kit, field, 4)
    wait_for_cold(kit, field)
    kit.rules.combat._death.kill(field, priest, [])
    health = field.player.health.hp
    kit.perform(field, "wait")
    assert cold(field) is None and field.player.health.hp >= health


def test_a_copy_of_the_world_sees_the_same_waves(kit, field):
    priest_at(kit, field, 4)
    wait_for_cold(kit, field)
    copy = field.clone()
    for world in (field, copy):
        for _ in range(5):
            kit.perform(world, "wait")
    assert WorldFingerprint.of(field) == WorldFingerprint.of(copy)
