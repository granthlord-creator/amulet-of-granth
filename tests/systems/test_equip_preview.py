"""
Classes or Structs:
    None

Purpose:
    This module tests the preview of wearing an item from the bag.
    The numbers in the tooltip must match what really happens afterwards.
    Looking at an item must never change the player.

Description:
    Every piece of gear is previewed and then really equipped with the EquipmentSystem.
    The previewed stats are compared with the real ones.
    Consumables have no preview and must return nothing.
"""

from __future__ import annotations

from aog.ui.inventory.gear_comparison import GearComparison


def test_preview_matches_really_wearing_the_item(kit):
    world = kit.world(1)
    player = world.player
    start = dict(player.equipment.slots)
    for item in kit.content.items.values():
        player.equipment.slots = dict(start)
        player.inventory.cells = [None] * len(player.inventory.cells)
        index = kit.put(world, item.key)
        worn = dict(player.equipment.slots)
        compared = kit.rules.preview.compare(player, index)
        assert player.equipment.slots == worn and player.inventory.cells[index] == item.key
        if item.consumable:
            assert compared is None
            continue
        slot = kit.rules.preview.slot_for(player, item.key)
        assert kit.rules.equipment.equip(player, index, slot)
        assert compared[1] == kit.rules.stats.derive(player)


def test_floor_gear_is_compared_even_with_a_full_bag(kit):
    world = kit.world(1)
    player = world.player
    player.inventory.cells = ["leather_boots"] * len(player.inventory.cells)
    cells, worn = list(player.inventory.cells), dict(player.equipment.slots)
    for item in kit.content.items.values():
        lines = GearComparison.floor_lines(world, kit.rules, item.key)
        assert bool(lines) is not item.consumable, item.key
    assert player.inventory.cells == cells and player.equipment.slots == worn
