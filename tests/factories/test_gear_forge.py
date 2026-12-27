"""
Classes or Structs:
    None

Purpose:
    This module checks that bases and materials combine into the promised items.
    Materials have to be real steps up, and the Dungeon may only offer the first three.
    The extras of cloth, leather and special materials must reach the hero's numbers.

Description:
    Item numbers are compared across tiers for every base in the catalog.
    Loot odds are sampled with fixed seeds, so the results never change between runs.
    Worn gear is read back through the StatsSystem and the stat breakdown.
"""

from __future__ import annotations

import random
from collections import Counter

from aog.content.gear_rank_catalog import ARMOUR, GearRankCatalog
from aog.core.item_key import ItemKey

GROWING = ("attack", "ranged_attack", "defense", "spell_power", "fists", "mana")


def test_every_base_exists_in_every_tier_and_grows(kit):
    catalog = kit.content.gear
    assert len(catalog.bases) == 33
    for base in catalog.bases:
        ladder = [kit.content.item(catalog.keys[base.key, tier][0]) for tier in range(1, 7)]
        assert len(catalog.keys[base.key, 6]) == 3
        for name in base.tiers:
            values = [getattr(item, name) for item in ladder]
            assert name in GROWING and values == sorted(set(values)), (base.key, name)


def test_names_read_like_material_plus_base(kit):
    naming, world = kit.rules.naming, kit.world(1)
    assert naming.name(world, "hide_hood") == "Hide Hood"
    assert naming.name(world, "steel_sword+2~fire") == "Fiery Steel Sword +2"
    assert naming.name(world, "yew_longbow") == "Yew Longbow"


def test_floors_offer_their_materials(kit):
    loot, rng = kit.rules.loot.factory, random.Random(3)

    def tiers(floor: int) -> Counter[int]:
        found = Counter(kit.content.item(loot.forged(floor, rng)).tier for _ in range(1500))
        surprises = [tier for tier, count in found.items() if count < 15]
        assert sum(found.pop(tier) for tier in surprises) < 20
        return found

    assert set(tiers(1)) == set(tiers(3)) == {1}
    assert set(tiers(5)) == {1, 2} and set(tiers(9)) == {2}
    twelve, fourteen = tiers(12), tiers(14)
    assert set(twelve) == set(fourteen) == {2, 3}
    assert 0.05 < twelve[3] / 1500 < 0.11 and 0.16 < fourteen[3] / 1500 < 0.24


def test_ranks_and_elements_follow_their_odds(kit):
    loot, rng = kit.rules.loot.factory, random.Random(5)
    keys = [loot.random_gear(8, rng) for _ in range(20000)]
    forged = [key for key in keys if kit.content.item(key).tier and kit.content.item(key).base]
    side = GearRankCatalog.side
    armour = [key for key in forged if side(kit.content.item(key)) == ARMOUR]
    ranks = Counter(kit.content.item(key).rank for key in armour)
    assert abs(ranks["magic"] / len(armour) - 0.14) < 0.02
    assert abs(ranks["awakened"] / len(armour) - 0.157) < 0.02
    assert ranks["legendary"] / len(armour) < 0.008
    weapons = [key for key in forged if key not in armour]
    assert not any(kit.content.item(key).rank == "magic" for key in weapons)
    melee = [key for key in weapons if not kit.content.item(key).launcher]
    assert 0.02 < sum(bool(ItemKey.parse(key).element) for key in melee) / len(melee) < 0.06
    assert not any(ItemKey.parse(key).element for key in armour)


def test_champions_never_drop_anything_plain(kit):
    loot, rng = kit.rules.loot.factory, random.Random(6)
    for floor in (2, 9, 14):
        for _ in range(300):
            key = loot.champion_gear(floor, rng)
            parsed, item = ItemKey.parse(key), kit.content.item(key)
            assert item.rank or parsed.element or parsed.plus
            assert not item.is_ammo


def test_cloth_and_leather_extras_reach_the_hero(kit):
    world = kit.world(1, "monk")
    player, stats = world.player, kit.rules.stats
    slots = player.equipment.slots
    slots.clear()
    bare, mana, power = stats.derive(player), stats.max_mana(player), stats.ability_pct(player)
    slots |= {"gloves": "silk_wraps", "boots": "silk_sandals", "helmet": "silk_cowl"}
    worn = stats.derive(player)
    assert worn.weapon == bare.weapon + 3
    assert stats.max_mana(player) == mana + 6 and stats.ability_pct(player) == power + 3
    slots |= {"gloves": "hide_gloves", "armor": "hide_jerkin", "helmet": "hide_hood"}
    assert stats.derive(player).crit == bare.crit + 3
    assert stats.derive(player).stealth == bare.stealth + 9


def test_everyone_blocks_with_a_shield(kit):
    for klass, bonus in (("alchemist", 0), ("warrior", 15)):
        player = kit.world(1, klass).player
        player.equipment.slots["hand2"] = "iron_kite_shield"
        assert kit.rules.stats.derive(player).block == 10 + bonus


def test_special_materials_keep_their_character(kit):
    items, limit = kit.content.items, kit.content.max_enchant
    assert limit("iron_sword") == 5 and limit("orichalcum_sword+6") == 7
    assert items["elven_sword"].attack_time == 90
    player = kit.world(1, "warrior").player
    player.equipment.slots["armor"] = "steel_plate"
    loud = kit.rules.stats.derive(player).stealth
    player.equipment.slots["armor"] = "elven_plate"
    assert kit.rules.stats.derive(player).stealth == loud + 4
