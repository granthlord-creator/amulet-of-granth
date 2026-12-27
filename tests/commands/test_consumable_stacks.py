"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests cover scrolls and potions that share one bag slot.
    Every way of using one must leave the rest of the stack alone.
    Without them a single sip could empty a whole stack.

Description:
    Bags are set up by hand and changed through real commands.
    Stacks are compared as item keys, which is also what a save holds.
    Crafting skills are tested here too, because they take potions from the bag.
"""

from __future__ import annotations

import pytest

from aog.ui.brew_picker_panel import BrewPickerPanel


def hero(kit, *bag: str, klass: str = "warrior"):
    world = kit.open_field(kit.world(4, klass))
    cells = world.player.inventory.cells
    cells[:] = [*bag, *[None] * (len(cells) - len(bag))]
    return world, cells


def test_picking_up_joins_the_stack_even_in_a_full_bag(kit):
    world, cells = hero(kit, "potion_haste")
    cells[1:] = ["iron_dagger"] * (len(cells) - 1)
    world.floor_items[world.player.position.point] = "potion_haste"
    assert kit.perform(world, "pickup") is not None
    assert cells[0] == "potion_haste*2"
    world.floor_items[world.player.position.point] = "potion_might"
    assert kit.perform(world, "pickup") is None


def test_spell_tomes_do_not_stack(kit):
    world, cells = hero(kit, "tome_spark")
    world.floor_items[world.player.position.point] = "tome_spark"
    kit.perform(world, "pickup")
    assert cells[:2] == ["tome_spark", "tome_spark"]


def test_using_takes_one_and_dropping_takes_all(kit):
    world, cells = hero(kit, "potion_haste*3", "scroll_fog*2")
    assert kit.perform(world, "use", 0) is not None
    assert cells[0] == "potion_haste*2" and world.identification.knows("potion_haste")
    assert kit.perform(world, "drop_inv", 0) is not None
    assert cells[0] is None and "potion_haste*2" in world.floor_items.values()
    assert kit.perform(world, "use", 1) is not None and cells[1] == "scroll_fog"
    assert kit.perform(world, "use", 1) is not None and cells[1] is None


def test_destroying_removes_the_stack_without_a_trace(kit):
    world, cells = hero(kit, "potion_haste*3")
    floor, turn = dict(world.floor_items), world.turn
    assert kit.perform(world, "destroy_inv", 0) is not None
    assert cells[0] is None and world.floor_items == floor and world.turn == turn
    assert kit.perform(world, "destroy_inv", 0) is None


def test_moving_and_sorting_merge_stacks(kit):
    world, cells = hero(kit, "potion_haste*2", "scroll_fog", "potion_haste", "scroll_fog*4")
    assert kit.perform(world, "inv_move", 2, 0) is not None
    assert cells[0] == "potion_haste*3" and cells[2] is None
    assert kit.perform(world, "sort_bag") is not None
    assert cells[:3] == ["potion_haste*3", "scroll_fog*5", None]


@pytest.mark.parametrize(
    ("bag", "after"),
    [
        (["potion_might*3"], ["potion_might", "potion_healing"]),
        (["potion_might*2"], ["potion_healing", None]),
        (["potion_healing*2", "potion_might", "potion_sloth*2"], ["potion_healing*3"]),
    ],
)
def test_distill_takes_two_from_stacks(kit, bag, after):
    world, cells = hero(kit, *bag, klass="alchemist")
    assert kit.perform(world, "ability", "distill") is not None
    assert cells[: len(after)] == after


def test_distill_needs_room_for_the_new_potion(kit):
    world, cells = hero(kit, "potion_might*5", klass="alchemist")
    cells[1:] = ["iron_dagger"] * (len(cells) - 1)
    assert kit.perform(world, "ability", "distill") is None
    assert cells[0] == "potion_might*5"


def test_pouring_and_the_bomb_menu_count_the_stack(kit):
    world, cells = hero(kit, "potion_might*3", "potion_sloth", klass="alchemist")
    options = BrewPickerPanel.options(world, kit.rules)
    assert [(o.icon, o.count, o.bag_index) for o in options[1:]] == [
        ("potion_might", 3, 0),
        ("potion_sloth", 1, 1),
    ]
    assert kit.perform(world, "pour", 0) is not None
    assert cells[0] == "potion_might*2" and world.player.craft.brew == "potion_might"
    x, y = world.player.position.point
    kit.place(world, "orc", (x + 3, y))
    world.visible[:] = True
    assert kit.perform(world, "throw_brew", 0, x + 3, y) is not None
    assert cells[0] == "potion_might"
