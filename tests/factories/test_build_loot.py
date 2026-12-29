"""
Classes or Structs:
    None

Purpose:
    These tests check how the loot tables make room for builds.
    Difficult items, traits of one weapon, opposed rings and flawed legendaries have fixed shares.
    They also make sure that outdated plain pieces become rarer.

Description:
    Large samples are rolled with fixed seeds and compared with the promised shares.
    The margins are wide enough that only a real change of the tables breaks them.
    No world is needed, so the module runs quickly.
"""

from __future__ import annotations

import random

from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, TrinketKey
from aog.factories.trait_picker import TraitPicker
from aog.factories.trinket_roller import TrinketRoller


def picks(kit, key: str, count: int = 20000) -> list:
    rng, item = random.Random(5), kit.content.item(key)
    return [TraitPicker.for_gear(kit.content.ranks.catalog, item, rng) for _ in range(count)]


def test_a_quarter_is_difficult_and_a_quarter_is_the_weapons_own(kit):
    for key in ("steel_sword", "yew_longbow", "yew_staff", "yew_orb"):
        found = picks(kit, key)
        base = kit.content.item(key).base
        assert abs(sum(t.difficult for t in found) / len(found) - 0.25) < 0.02, key
        own = sum(base in t.bases and not t.difficult for t in found)
        assert abs(own / len(found) - 0.25) < 0.02, key


def test_shared_traits_prefer_fitting_weapons(kit):
    def share(key: str, trait: str) -> float:
        found = [t.key for t in picks(kit, key)]
        return found.count(trait) / len(found)

    assert share("steel_dagger", "fiery") > 1.15 * share("steel_mace", "fiery")
    assert share("steel_greataxe", "eager") > 1.4 * share("steel_mace", "eager")
    assert share("steel_axe", "hungry") > 1.4 * share("steel_mace", "hungry")


def test_heavy_crossbows_never_roll_piercing(kit):
    traits = kit.content.ranks.catalog.traits_of
    assert "piercing" not in {t.key for t in traits(kit.content.item("yew_heavy_crossbow"))}
    assert "piercing" in {t.key for t in traits(kit.content.item("yew_light_crossbow"))}


def test_opposed_rings_give_twice_and_take_half(kit):
    roller, rng = TrinketRoller(kit.content.trinkets.catalog), random.Random(3)
    ring = kit.content.trinkets.catalog.kinds["ring"]
    keys = [roller.of_rank(ring, MAGIC, 3, rng) for _ in range(3000)]
    opposed = [k for k in keys if any(value < 0 for _, value in k.rolls)]
    assert abs(len(opposed) / len(keys) - 0.33) < 0.03
    item = kit.content.item("ring@magic3.fire:32.frost:-16.str:2")
    assert item.name == "Ring of Embers" and item.resists == {"fire": 32, "frost": -16}
    for key in opposed:
        (good, much), (bad, less), _ = key.rolls
        assert {good, bad} in ({"fire", "frost"}, {"venom", "storm"}) and much == -2 * less


def test_the_crypts_favour_frost(kit):
    roller, rng = TrinketRoller(kit.content.trinkets.catalog), random.Random(3)
    for branch, share in (("crypts", 0.5), ("dungeon", 0.25)):
        found = [roller.element(branch, rng) for _ in range(6000)]
        assert abs(found.count("frost") / len(found) - share) < 0.02


def test_a_third_of_legendaries_is_flawed(kit):
    roller, rng = TrinketRoller(kit.content.trinkets.catalog), random.Random(3)
    ring = kit.content.trinkets.catalog.kinds["ring"]
    flawed = 0
    for _ in range(3000):
        rolls = roller.of_rank(ring, LEGENDARY, 3, rng).rolls
        bad = [name for name, value in rolls if value < 0]
        assert len({name for name, _ in rolls}) == len(rolls) == (7 if bad else 5)
        assert len(bad) <= 1
        flawed += len(bad)
    assert abs(flawed / 3000 - 0.33) < 0.03


def test_even_the_smallest_pool_is_enough_for_a_flawed_legendary(kit):
    roller, rng = TrinketRoller(kit.content.trinkets.catalog), random.Random(3)
    for kind in kit.content.trinkets.catalog.kinds.values():
        for tier in range(1, 7):
            for _ in range(200):
                rolls = roller.of_rank(kind, LEGENDARY, tier, rng).rolls
                bad = sum(value < 0 for _, value in rolls)
                good = 5 if tier < 5 else 6
                assert len({name for name, _ in rolls}) == len(rolls) == good + 2 * bad


def test_outdated_plain_pieces_are_rare(kit):
    loot, rng = kit.rules.loot.factory, random.Random(3)
    floors = [f for f, it in enumerate(kit.content.floors, 1) if it.gear_tiers[1] in (0.38, 38)]
    assert floors
    for floor in floors[:2]:
        odds = kit.content.floors[floor - 1].gear_tiers
        usual = odds.index(max(odds)) + 1
        items = [kit.content.item(loot.random_gear(floor, rng)) for _ in range(6000)]
        forged = [it for it in items if it.base]
        old = [it for it in forged if it.tier < usual and not it.rank]
        expected = sum(odds[: usual - 1]) / sum(odds)
        assert len(old) / len(forged) < expected * 0.6


def test_new_bases_drop_and_the_ashen_tome_does_not(kit):
    loot, rng = kit.rules.loot.factory, random.Random(3)
    keys = [loot.random_gear(12, rng) for _ in range(12000)]
    bases = [kit.content.item(key).base for key in keys]
    assert "ash_tome" not in keys and "ash_tome" in kit.content.items
    assert len({base for base in bases if base}) == 33
    assert 0 < bases.count("staff") < bases.count("spear")


def test_fussy_items_remember_their_school(kit):
    ranker, rng = kit.rules.loot.factory._ranker, random.Random(3)
    staff = kit.content.item("yew_staff")
    keys = {ranker.awakened(staff, "fussy", rng) for _ in range(200)}
    assert len({TrinketKey.parse(key).rolls[0] for key in keys}) == 7
    for key in keys:
        parsed = TrinketKey.parse(key)
        assert (parsed.rank, parsed.word, len(parsed.rolls)) == (AWAKENED, "fussy", 3)
