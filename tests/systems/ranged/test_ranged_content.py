"""
Classes or Structs:
    None

Purpose:
    This module checks that the ranged item data is complete and sensible.
    There must be many tiered bows and crossbows with distinct identities and matching ammunition.
    Ranged gear must actually be able to drop as loot.

Description:
    Tests read the ContentRegistry loaded from items json and items_ranged json.
    Identity checks look for double shots, slow heavy bows, fast light bows and piercing crossbows.
    The loot test rolls the LootFactory with a fixed seed many times.
"""

from __future__ import annotations

import random


def launchers(kit, kind: str):
    return [it for it in kit.content.items.values() if it.is_launcher and it.launcher == kind]


def test_many_tiered_launchers(kit):
    bows, crossbows = launchers(kit, "bow"), launchers(kit, "crossbow")
    assert len({it.base for it in bows}) == 3 and len({it.base for it in crossbows}) == 3
    assert {it.tier for it in bows} == set(range(1, 7))
    for it in bows + crossbows:
        assert it.reach <= 8 and it.shots == 1
        assert it.two_handed and it.reach > 0 and it.velocity > 0 and it.ranged_attack > 0


def test_bow_identities_exist(kit):
    items = kit.content.items
    quick, slow = items["oak_shortbow"], items["oak_longbow"]
    assert quick.attack_time == 100 < slow.attack_time
    assert all(it.attack_time >= 100 for it in launchers(kit, "bow"))
    bows = {it.base: it.attack_time for it in launchers(kit, "bow") if it.tier == 1}
    bolts = {it.base: it.attack_time for it in launchers(kit, "crossbow") if it.tier == 1}
    # Three quick bolts and a turn of reloading keep the old pace of a repeating crossbow.
    assert bolts.pop("repeating_crossbow") == 100
    assert min(bolts.values()) > sorted(bows.values())[1] and max(bolts.values()) == 210
    assert quick.ranged_attack < slow.ranged_attack and quick.reach < slow.reach
    assert all(it.armor_pierce for it in launchers(kit, "crossbow"))


def test_every_ammo_fits_a_launcher_and_stacks(kit):
    ammo = [it for it in kit.content.items.values() if it.is_ammo]
    assert sum(1 for it in ammo if it.launcher == "bow") >= 6
    assert sum(1 for it in ammo if it.launcher == "crossbow") >= 6
    for it in ammo:
        assert it.launcher in ("bow", "crossbow") and it.stack > 0
        assert it.slots == ("ammo",)


def test_ranged_gear_drops_as_loot(kit):
    rng = random.Random(1)
    rolls = [kit.content.item(kit.rules.loot.factory.random_gear(6, rng)) for _ in range(400)]
    assert any(it.is_launcher for it in rolls)
    assert any(it.is_ammo for it in rolls)
