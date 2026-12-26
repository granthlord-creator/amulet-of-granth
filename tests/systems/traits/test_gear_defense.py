"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests keep small gear from becoming a second suit of armour.
    A belt or cape may add three Defense at most, whatever its enchantment.
    Rings and amulets must never add any.

Description:
    Every real item of the game is checked, so new content follows the rule too.
    The numbers are read through GearDefense and through the stats of a dressed hero.
    No randomness is involved.
"""

from __future__ import annotations

from aog.systems.traits.gear_defense import GearDefense


def test_small_gear_never_adds_much_defense(kit):
    for item in kit.content.items.values():
        given = GearDefense.of(item, 9)
        if item.kind in ("ring", "amulet"):
            assert given == 0, item.key
        elif item.kind in ("belt", "cape"):
            assert given <= 3, item.key


def test_an_enchanted_mantle_gives_three(kit):
    player = kit.world(1, "alchemist").player
    bare = kit.rules.stats.derive(player).defense
    player.equipment.slots["cape"] = "ashen_mantle+2"
    assert kit.rules.stats.derive(player).defense == bare + 3


def test_armour_still_gains_three_for_each_enchantment(kit):
    plate = kit.content.item("iron_plate")
    assert GearDefense.of(plate, 2) == plate.defense + 6
