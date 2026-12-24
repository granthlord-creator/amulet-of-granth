"""
Classes or Structs:
    None

Purpose:
    This module tests equipping, picking up and sorting ammunition stacks.
    Only ammunition may go in the ammo slot, and ammunition fits nowhere else.
    Matching stacks must merge when picked up, equipped or dragged onto each other.

Description:
    Tests drive real commands through timelines and the GameKit give and put helpers.
    Stacks are checked through their item keys and the shared AmmoStacks counter.
    Free bag moves must stay free even when they merge two stacks.
"""

from __future__ import annotations


def test_ammo_slot_accepts_only_ammo(kit):
    tl = kit.timeline(2, "rogue")
    kit.give(tl, "arrows")
    kit.give(tl, "oak_shortbow")
    cells = tl.world.player.inventory.cells
    arrows, bow = cells.index("arrows"), cells.index("oak_shortbow")
    assert kit.step(tl, "equip", bow, "ammo") is None
    assert kit.step(tl, "equip", arrows, "hand1") is None
    assert kit.step(tl, "equip", arrows, "ammo") is not None
    assert kit.step(tl, "equip", bow, "hand1") is not None
    worn = tl.world.player.equipment.slots
    assert worn["ammo"] == "arrows" and worn["hand1"] == "oak_shortbow" and "hand2" not in worn
    assert kit.rules.ranged.fire_label(tl.world.player) == "Fire Bow"


def test_equipping_a_matching_stack_merges_it(kit):
    tl = kit.timeline(2, "rogue")
    tl.world.player.equipment.slots["ammo"] = "bolts*5"
    index = kit.put(tl.world, "bolts*4")
    assert kit.step(tl, "equip", index, "ammo") is not None
    assert tl.world.player.equipment.slots["ammo"] == "bolts*9"
    assert tl.world.player.inventory.cells[index] is None


def test_pick_up_tops_up_the_worn_quiver(kit):
    tl = kit.timeline(4, "rogue")
    world = tl.world
    world.player.equipment.slots["ammo"] = "arrows*10"
    bag = list(world.player.inventory.cells)
    kit.give(tl, "arrows*3")
    assert world.player.equipment.slots["ammo"] == "arrows*13"
    assert world.player.inventory.cells == bag
    assert world.player.position.point not in world.floor_items


def test_pick_up_merges_even_with_a_full_bag(kit):
    tl = kit.timeline(4, "rogue")
    cells = tl.world.player.inventory.cells
    for index, key in enumerate(cells):
        if key is None:
            cells[index] = "iron_dagger"
    cells[0] = "bolts*2"
    kit.give(tl, "bolts*5")
    assert cells[0] == "bolts*7"


def test_dragging_stacks_together_merges_them_for_free(kit):
    tl = kit.timeline(4, "rogue")
    a, b = kit.put(tl.world, "arrows*4"), kit.put(tl.world, "arrows*6")
    cells = tl.world.player.inventory.cells
    turn = tl.world.turn
    assert kit.step(tl, "inv_move", a, b) is not None
    assert cells[b] == "arrows*10" and cells[a] is None
    assert tl.world.turn == turn
