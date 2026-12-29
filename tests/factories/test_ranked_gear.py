"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests cover how weapons, shields and armour get a rank.
    A ranked piece must keep everything that its plain version gives.
    Traits must only turn up in the slots where players look for them.

Description:
    Keys are compared as plain text, just like in a save.
    Large samples use a fixed seed, so the results never change.
    Trait effects have their own tests next to the systems.
"""

from __future__ import annotations

import random
from collections import Counter

from aog.content.constants import RESIST_NAMES
from aog.core.item_key import ItemKey
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, TrinketKey
from aog.factories.gear_ranker import GearRanker
from aog.factories.ranked_samples import RankedSamples
from aog.factories.trinket_roller import TrinketRoller


def ranker(kit) -> GearRanker:
    return GearRanker(kit.content, TrinketRoller(kit.content.trinkets.catalog))


def test_a_magic_helm_is_the_plain_one_and_a_resistance(kit):
    plain = kit.content.item("steel_helm")
    magic = kit.content.item("steel_helm@magic3.frost:16")
    assert magic.name == "Steel Helm of Frost Resistance"
    assert (magic.defense, magic.heavy, magic.tier) == (plain.defense, plain.heavy, plain.tier)
    assert magic.resists == {"frost": 16} and not plain.resists


def test_a_legendary_adds_to_the_numbers_of_its_base(kit):
    plain = kit.content.item("steel_plate")
    best = kit.content.item("steel_plate@legendary3.Crotux.int:3.defense:2.mana:10.fire:14")
    assert best.name == "Steel Plate of Crotux" and best.defense == plain.defense + 2
    assert (best.stats["int"], best.stats["spd"], best.mana) == (3, plain.stats["spd"], 10)


def test_ranked_gear_can_still_be_enchanted(kit):
    key = "steel_helm@awakened3.watchful+2"
    assert ItemKey.parse(key).plus == 2
    assert kit.content.item(key).name == "Watchful Steel Helm"


def test_feathered_plate_is_lighter(kit):
    plain, light = (
        kit.content.item(key) for key in ("steel_plate", "steel_plate@awakened3.feathered")
    )
    assert (light.noise, light.burden) == (plain.noise // 2, plain.burden // 2)
    assert plain.stats["spd"] < 0 and "spd" not in light.stats
    assert light.defense == plain.defense


def test_every_base_can_be_awakened_with_its_own_traits(kit):
    rng, rolls = random.Random(1), ranker(kit)
    catalog = kit.content.ranks.catalog
    for item in list(kit.content.items.values()):
        if not item.base:
            continue
        assert len(catalog.traits_of(item)) >= 2, item.key
        for rank in (AWAKENED, LEGENDARY):
            assert kit.content.has_item(rolls.of_rank(item, rank, rng))
    names = {t.key for t in catalog.traits_of(kit.content.item("silk_robe"))}
    assert names == {"thorned", "stubborn", "thin_skinned"}
    assert "silent" in {t.key for t in catalog.traits_of(kit.content.item("yew_longbow"))}
    assert "silent" not in {t.key for t in catalog.traits_of(kit.content.item("steel_sword"))}


def test_legendary_weapons_never_give_defense(kit):
    rng, rolls = random.Random(2), ranker(kit)
    sword = kit.content.item("elven_sword")
    for _ in range(200):
        key = TrinketKey.parse(rolls.of_rank(sword, LEGENDARY, rng))
        flawed = any(value < 0 for _, value in key.rolls)
        names = [name for name, _ in key.rolls]
        assert len(names) == len(set(names)) == (8 if flawed else 6)
        assert not {"defense", "spd", "sand"} & set(names)


def test_awakened_gear_has_a_trait_and_two_affixes(kit):
    rng, rolls = random.Random(3), ranker(kit)
    helm, resisting = kit.content.item("steel_helm"), 0
    for _ in range(4000):
        key = TrinketKey.parse(rolls.of_rank(helm, AWAKENED, rng))
        names = [name for name, _ in key.rolls]
        resists = sum(name in RESIST_NAMES for name in names)
        assert key.word and len(names) == len(set(names)) == 2 and resists <= 1
        resisting += resists
    assert abs(resisting / 4000 - 0.25) < 0.03


def test_affixes_prefer_what_fits_the_base(kit):
    def common(key: str) -> list[str]:
        rng, rolls, item = random.Random(4), ranker(kit), kit.content.item(key)
        found = Counter(
            name
            for _ in range(3000)
            for name, _ in TrinketKey.parse(
                ItemKey.base_of(rolls.of_rank(item, AWAKENED, rng))
            ).rolls[-2:]
        )
        assert set(kit.content.ranks.catalog.stats_of(item)) <= set(found), "nothing is impossible"
        return [name for name, _ in found.most_common()]

    assert common("steel_warhammer")[:2] == ["str", "crit"]
    assert set(common("steel_dagger")[:3]) == {"dex", "stealth", "crit"}
    assert common("yew_staff")[:2] == ["int", "mana"]
    assert set(common("steel_plate")[:3]) == {"vit", "health", "str"}


def test_every_base_knows_what_fits_it(kit):
    bases = {item.base for item in kit.content.items.values() if item.base}
    assert set(kit.content.ranks.catalog.stat_weights) == bases


def test_an_element_keeps_its_affixes(kit):
    key = "steel_sword@awakened3.str:2.crit:4~fire"
    sword = kit.content.item(key)
    assert (sword.rank, sword.stats["str"], sword.crit) == (AWAKENED, 2, 4)
    assert kit.rules.naming.name(kit.world(1), key) == "Fiery Steel Sword"


def test_a_fussy_school_is_no_resistance(kit):
    staff = kit.content.item("yew_staff@awakened3.fussy.fire:25.int:2.fire:14")
    assert staff.mods["fussy_fire"] == 25
    assert staff.resists == {"fire": 14} and staff.stats["int"] == 2


def test_samples_show_every_trait_and_rank(kit):
    samples = RankedSamples.of(kit.content)
    traits = kit.content.ranks.catalog.traits.values()
    words = {TrinketKey.parse(key).word for key in samples}
    assert {trait.key for trait in traits if not trait.element} <= words
    assert {item.rank for item in samples.values()} == {MAGIC, AWAKENED, LEGENDARY}
