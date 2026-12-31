"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests cover how small gear is written down, built and rolled.
    Every roll must survive the trip through its key.
    Strong finds must stay rare without ever being impossible.

Description:
    Keys are compared as plain text, just like in a save.
    Large samples use a fixed seed, so the results never change.
    The odds of the floors are read from the content.
"""

from __future__ import annotations

import random
from collections import Counter

import pytest

from aog.content.constants import RESIST_NAMES
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, PLAIN, TrinketKey
from aog.factories.legend_namer import RUDE, LegendNamer
from aog.factories.trinket_roller import TrinketRoller
from aog.factories.trinket_samples import TrinketSamples


def test_a_key_survives_the_round_trip(kit):
    roller, rng = TrinketRoller(kit.content.trinkets.catalog), random.Random(4)
    for _ in range(300):
        text = roller.roll("crypts", rng.randint(1, 6), rng)
        assert TrinketKey.parse(text).text == text
        assert not set("+~*") & set(text)


def test_each_rank_gives_what_it_promises(kit):
    ring = kit.content.item("ring@magic2.frost:12.str:2")
    assert (ring.name, ring.stats, ring.resists) == (
        "Ring of Frost Resistance",
        {"str": 2},
        {"frost": 12},
    )
    cape = kit.content.item("cape@awakened3.slippery.stealth:8")
    assert (cape.name, cape.stealth, cape.mods) == ("Slippery Cape", 8, {"slippery": 1})
    amulet = kit.content.item("amulet@legendary3.Crotux.int:3.mana:10.fire:14.frost:11")
    assert amulet.name == "Amulet of Crotux" and amulet.mana == 10 and len(amulet.resists) == 2


def test_small_gear_is_never_a_named_piece_and_champions_carry_nothing_plain(kit):
    loot, rng = kit.rules.loot.factory, random.Random(8)
    for floor in (1, 8, 20):
        for _ in range(1500):
            item = kit.content.item(loot.random_gear(floor, rng))
            if item.kind in ("ring", "amulet", "cape", "belt"):
                assert item.rank in ("", MAGIC, AWAKENED, LEGENDARY) and not item.unique
            assert kit.content.item(loot.champion_gear(floor, rng)).rank


def test_a_material_gives_half_a_magic_resistance(kit):
    ring = kit.content.item("ruby_ring@plain3")
    assert (ring.name, ring.rank, ring.resists, ring.stats) == ("Ruby Ring", "", {"fire": 8}, {})
    same = kit.content.item("ruby_ring@magic3.fire:16.str:2")
    assert (same.name, same.resists) == ("Ruby Ring of Fire Resistance", {"fire": 24})
    winter = kit.content.item("ruby_ring@magic3.frost:32.fire:-16.str:2")
    assert (winter.name, winter.resists) == ("Ruby Ring of Winter", {"fire": -8, "frost": 32})
    assert kit.content.item("basilisk_belt@awakened2.thrifty.vit:2").name == "Thrifty Basilisk Belt"


def test_every_material_is_equally_common(kit):
    roller, rng = TrinketRoller(kit.content.trinkets.catalog), random.Random(6)
    for kind in kit.content.trinkets.catalog.kinds.values():
        made = Counter(roller.of_rank(kind, PLAIN, 2, rng).kind for _ in range(8000))
        elements = {next(iter(kit.content.item(f"{name}@plain2").resists)) for name in made}
        assert len(made) == len(elements) == 4
        assert all(abs(count / 8000 - 0.25) < 0.03 for count in made.values())


def test_awakened_small_gear_has_two_affixes_and_rarely_a_resistance(kit):
    roller, rng = TrinketRoller(kit.content.trinkets.catalog), random.Random(6)
    ring, resisting = kit.content.trinkets.catalog.kinds["ring"], 0
    for _ in range(4000):
        names = [name for name, _ in roller.of_rank(ring, AWAKENED, 3, rng).rolls]
        resists = sum(name in RESIST_NAMES for name in names)
        assert len(names) == len(set(names)) == 2 and resists <= 1
        resisting += resists
    assert abs(resisting / 4000 - 0.25) < 0.03


def test_ranks_follow_their_odds(kit):
    roller, rng = TrinketRoller(kit.content.trinkets.catalog), random.Random(2)
    ranks = Counter(TrinketKey.parse(roller.roll("dungeon", 2, rng)).rank for _ in range(20000))
    assert abs(ranks[AWAKENED] / 200 - 15) < 1.5
    assert abs(ranks[PLAIN] / 200 - 50) < 1.5
    assert 0.6 < ranks[LEGENDARY] / 200 < 1.4


def test_every_floor_can_surprise_but_hardly_ever_does(kit):
    for floor in kit.content.floors:
        odds = floor.gear_tiers
        assert len(odds) == 6 and all(chance > 0 for chance in odds[3:])
        assert sum(odds[3:]) <= 0.03


def test_legendary_names_are_new_and_clean():
    rng = random.Random(1)
    names = [LegendNamer.name(rng) for _ in range(3000)]
    assert len(set(names)) > 2990
    assert not any(rude in name.lower() for name in names for rude in RUDE)


@pytest.mark.parametrize("key", ["ring@", "ring@magic", "ring@magic2", "hat@magic2.frost:1", "x",
                                 "ring@plain2", "ruby_belt@plain2", "tin_ring@plain2"])
def test_broken_keys_are_no_items(kit, key):
    assert not kit.content.has_item(key)


def test_samples_show_every_trait(kit):
    forge = kit.content.trinkets
    shown = {TrinketKey.parse(key).word for key in TrinketSamples.of(forge)}
    assert set(forge.catalog.traits) <= shown
