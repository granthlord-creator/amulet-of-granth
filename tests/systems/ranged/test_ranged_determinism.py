"""
Classes or Structs:
    None

Purpose:
    This module tests that shooting is perfectly repeatable.
    Saves replay commands from a seed, and rewinds restore deep copies of the world.
    Arrows in flight, spent stacks and recovered missiles must all match exactly.

Description:
    One test clones an armed world and fires the same shots on both copies.
    Another fires through a Timeline and rewinds, comparing WorldFingerprint values.
    The fingerprint already covers worn keys, floor items and projectiles in flight.
"""

from __future__ import annotations

from aog.timeline.world_fingerprint import WorldFingerprint


def arm(world) -> None:
    worn = world.player.equipment.slots
    worn.pop("hand2", None)
    worn["hand1"], worn["ammo"] = "twin_string_bow", "frost_arrows"


def test_same_shots_on_a_clone_give_the_same_world(kit):
    world = kit.world(12)
    arm(world)
    kit.rules.fov.update(world)
    copy = world.clone()
    px, py = world.player.position.point
    for dx, dy in ((4, 0), (3, 3), (-5, 1), (0, -4)):
        a = kit.perform(world, "fire", px + dx, py + dy)
        b = kit.perform(copy, "fire", px + dx, py + dy)
        assert (a is None) == (b is None)
        assert WorldFingerprint.of(world) == WorldFingerprint.of(copy)


def test_rewinding_a_shot_restores_the_quiver(kit):
    tl = kit.timeline(9)
    arm(tl.world)
    kit.open_field(tl.world)
    px, py = tl.world.player.position.point
    kit.place(tl.world, "goblin", (px + 5, py))
    before = WorldFingerprint.of(tl.world)
    assert kit.step(tl, "fire", px + 5, py) is not None
    assert tl.world.player.equipment.slots["ammo"] != "frost_arrows"
    assert tl.rewind(1)
    assert WorldFingerprint.of(tl.world) == before
