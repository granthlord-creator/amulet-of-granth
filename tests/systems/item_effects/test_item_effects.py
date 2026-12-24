"""
Classes or Structs:
    None

Purpose:
    This module tests what scrolls and potions do.
    Using an item identifies its kind, and the Scroll of Identify reveals another item.
    Enchanting, blinking, teleporting, fog, noise and potion buffs must all work as described.

Description:
    Items are placed straight into the bag and used through UseItemCommand records.
    Derived numbers come from the StatsSystem and names from the ItemNamingSystem.
    Monsters are removed first where they could interfere with the check.
"""

from __future__ import annotations

import numpy as np


def test_using_identifies_and_identify_scroll_reveals_target(kit):
    world = kit.world(3)
    kit.clear_monsters(world)
    i = kit.put(world, "potion_healing")
    assert kit.perform(world, "use", i) is not None
    assert kit.rules.naming.is_known(world, "potion_healing")
    j = kit.put(world, "scroll_identify")
    k = kit.put(world, "potion_haste")
    assert kit.perform(world, "use", j, j) is None
    assert kit.perform(world, "use", j, k) is not None
    assert kit.rules.naming.is_known(world, "potion_haste")
    assert world.player.inventory.cells[k] == "potion_haste"


def test_enchant_scrolls_change_gear(kit):
    world = kit.world(4)
    kit.clear_monsters(world)
    player, stats = world.player, kit.rules.stats
    weapon, defense = stats.derive(player).weapon, stats.derive(player).defense
    kit.perform(world, "use", kit.put(world, "scroll_enchant_weapon"))
    kit.perform(world, "use", kit.put(world, "scroll_enchant_armor"))
    assert stats.derive(player).weapon == weapon + 1 and stats.derive(player).defense == defense + 3
    assert player.equipment.slots["hand1"] == "rusty_sword+1"
    kit.perform(world, "use", kit.put(world, "scroll_enchantment"))
    assert "~" in player.equipment.slots["hand1"] and stats.derive(player).procs
    name = kit.rules.naming.name(world, player.equipment.slots["hand1"])
    assert name.endswith(" Rusty Sword +1") and not name.startswith("Rusty")


def test_blink_and_teleport_move_you(kit):
    world = kit.world(5)
    kit.clear_monsters(world)
    position = world.player.position
    i = kit.put(world, "scroll_blink")
    assert kit.perform(world, "use", i, 0, 0) is None
    target = next(
        (int(x), int(y))
        for x, y in zip(*np.nonzero(world.visible & world.game_map.walkable))
        if (x, y) != position.point and world.blocker_at(x, y) is None
    )
    assert kit.perform(world, "use", i, *target) is not None
    assert position.point == target and world.player.inventory.cells[i] is None
    before = position.point
    kit.perform(world, "use", kit.put(world, "scroll_teleport"))
    assert world.player.position.point != before


def test_fog_blocks_sight_then_clears(kit):
    world = kit.world(6)
    kit.clear_monsters(world)
    seen = int(world.visible.sum())
    kit.perform(world, "use", kit.put(world, "scroll_fog"))
    assert int(world.visible.sum()) <= 9 < seen
    for _ in range(15):
        kit.perform(world, "wait")
    assert not world.fog and int(world.visible.sum()) > 9


def test_noise_wakes_the_floor(kit):
    world = kit.world(7)
    kit.perform(world, "use", kit.put(world, "scroll_noise"))
    assert all(m.awareness.aware for m in world.monsters())


def test_potion_buffs_expire(kit):
    world = kit.world(8)
    kit.clear_monsters(world)
    speed = kit.rules.stats.derive(world.player).speed
    kit.perform(world, "use", kit.put(world, "potion_haste"))
    assert kit.rules.stats.derive(world.player).speed == speed + 5
    for _ in range(30):
        kit.perform(world, "wait")
    assert kit.rules.stats.derive(world.player).speed == speed
