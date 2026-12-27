"""
Classes or Structs:
    None

Purpose:
    This module tests that spent arrows and bolts can be found again.
    Recovered missiles must land on the floor and merge into a matching stack there.
    Burning ammunition must never come back.

Description:
    Drop tests call AmmoRecovery directly on an open field.
    The shooting test fires many arrows into empty space and counts what lies on the floor.
    All randomness comes from the world's seeded generator, so results repeat.
"""

from __future__ import annotations


def test_drop_places_and_merges_single_missiles(kit):
    world = kit.open_field(kit.world(3))
    world.floor_items.clear()
    recovery = kit.rules.ranged.recovery
    px, py = world.player.position.point
    spot = (px + 2, py)
    assert recovery.drop(world, "arrows", spot)
    assert world.floor_items[spot] == "arrows*1"
    assert recovery.drop(world, "arrows", spot)
    assert world.floor_items[spot] == "arrows*2"


def test_drop_uses_a_neighbour_when_the_tile_holds_other_loot(kit):
    world = kit.open_field(kit.world(3))
    world.floor_items.clear()
    px, py = world.player.position.point
    spot = (px + 2, py)
    world.floor_items[spot] = "iron_dagger"
    assert kit.rules.ranged.recovery.drop(world, "bolts", spot)
    assert world.floor_items[spot] == "iron_dagger"
    assert "bolts*1" in world.floor_items.values()


def test_burning_ammo_is_never_recovered(kit):
    world = kit.open_field(kit.world(3))
    world.floor_items.clear()
    px, py = world.player.position.point
    for _ in range(30):
        assert not kit.rules.ranged.recovery.roll(world, "fire_arrows", (px + 2, py))
    assert not world.floor_items


def test_some_shot_arrows_land_on_the_floor(kit):
    world = kit.open_field(kit.world(8))
    worn = world.player.equipment.slots
    worn.pop("hand2", None)
    worn["hand1"], worn["ammo"] = "oak_hunting_bow", "arrows"
    world.floor_items.clear()
    px, py = world.player.position.point
    for _ in range(12):
        assert kit.perform(world, "fire", px + 5, py) is not None
    landed = sum(kit.rules.ranged.stacks.count(k) for k in world.floor_items.values())
    assert 0 < landed < 12
    assert worn["ammo"] == "arrows*18"
