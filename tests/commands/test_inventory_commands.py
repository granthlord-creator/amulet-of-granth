"""
Classes or Structs:
    None

Purpose:
    This module tests the bag and equipment commands.
    Sorting the bag is free, while equipping and unequipping take a turn.
    Invalid commands are refused without passing time or changing anything.

Description:
    Tests send commands through a Timeline so they are recorded like real play.
    Turn counts and fingerprints show whether time passed.
    Two-handed weapons must push both hand items back into the bag.
"""

from __future__ import annotations

from aog.timeline.world_fingerprint import WorldFingerprint


def test_invalid_action_does_not_pass_a_turn(kit):
    world = kit.world(1)
    before = WorldFingerprint.of(world)
    assert kit.perform(world, "pickup") is None or world.player.position.point in world.floor_items
    assert kit.perform(world, "bogus") is None
    assert WorldFingerprint.of(world) == before


def test_inventory_actions_and_free_moves(kit):
    tl = kit.timeline(2, "rogue")
    kit.give(tl, "hide_boots")
    turn = tl.world.turn
    assert kit.step(tl, "inv_move", 0, 7) is not None
    assert tl.world.turn == turn
    assert kit.step(tl, "equip", 7, "boots") is not None
    assert tl.world.player.equipment.slots["boots"] == "hide_boots"
    assert tl.world.turn == turn + 1
    assert kit.step(tl, "equip", 0, "helmet") is None
    assert kit.step(tl, "slot_swap", "hand1", "ring1") is None
    assert kit.step(tl, "slot_swap", "hand1", "hand2") is not None
    assert kit.step(tl, "unequip", "boots", -1) is not None
    assert tl.world.player.inventory.cells[0] == "hide_boots"


def test_two_handed_weapon_frees_off_hand(kit):
    tl = kit.timeline(3, "warrior")
    kit.give(tl, "iron_greatsword")
    assert kit.step(tl, "equip", 0, "hand1") is not None
    player = tl.world.player
    assert player.equipment.slots["hand1"] == "iron_greatsword" and "hand2" not in player.equipment
    assert "rusty_buckler" in player.inventory.cells and "rusty_sword" in player.inventory.cells
    assert kit.rules.stats.derive(player).attack_time == 150
