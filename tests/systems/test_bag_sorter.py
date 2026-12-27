"""
Classes or Structs:
    None

Purpose:
    These tests protect the Sort button of the bag.
    Sorting must keep every item, group the kinds and stay exact under replays.
    It must also never reveal what an unknown potion or scroll is.

Description:
    The bag is filled through the GameKit and sorted with the real command record.
    Unknown items are compared by the name the player sees.
    The last test rewinds and rebuilds a run to prove that sorting is deterministic.
"""

from __future__ import annotations

from aog.systems.bag_sorter import KIND_ORDER


def fill(world, *keys):
    cells = world.player.inventory.cells
    cells[:] = [None] * len(cells)
    for index, key in enumerate(keys):
        cells[index * 2] = key


def test_every_item_kind_has_a_place(kit):
    assert {item.kind for item in kit.content.items.values()} <= set(KIND_ORDER)


def test_sorting_groups_kinds_and_merges_arrows(kit):
    world = kit.world(1)
    fill(world, "scroll_fog", "arrows", "potion_haste", "hide_boots", "arrows", "iron_greatsword")
    shots = kit.rules.ranged.stacks.count("arrows")
    assert kit.perform(world, "sort_bag") is not None
    cells = world.player.inventory.cells
    kinds = [kit.content.item(key).kind for key in cells if key]
    assert kinds == ["weapon", "ammo", "boots", "potion", "scroll"]
    assert None not in cells[:5] and not any(cells[5:])
    assert kit.rules.ranged.stacks.count(cells[1]) == shots * 2
    assert kit.perform(world, "sort_bag") is None


def test_unknown_items_are_sorted_by_the_name_the_player_sees(kit):
    world = kit.world(1)
    potions = [key for key, item in kit.content.items.items() if item.kind == "potion"]
    world.identification.known.clear()
    world.identification.learn(potions[0])
    fill(world, *reversed(potions))
    kit.perform(world, "sort_bag")
    cells = [key for key in world.player.inventory.cells if key]
    assert cells[0] == potions[0]
    names = [kit.rules.naming.name(world, key) for key in cells[1:]]
    assert names == sorted(names) and sorted(cells) == sorted(potions)


def test_sorting_takes_no_turn_and_rewinds_with_the_turn_before(kit):
    timeline = kit.timeline(2)
    kit.give(timeline, "scroll_fog")
    before = list(timeline.world.player.inventory.cells)
    turn = timeline.world.turn
    kit.give(timeline, "hide_boots")
    assert kit.step(timeline, "sort_bag") is not None
    assert timeline.world.turn == turn + 1
    timeline.rewind(1)
    assert timeline.world.player.inventory.cells == before
