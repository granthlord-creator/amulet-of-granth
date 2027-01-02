"""
Classes or Structs:
    None

Purpose:
    This module tests what gear a beaten Champion leaves for a certain hero.
    Most of it must suit the class, and much of it must fit what the hero wears.
    Replays depend on the same fight always dropping the same piece.

Description:
    Hundreds of drops are rolled with fixed seeds for heroes who wear one chosen trait.
    The shares have wide margins, so only a real change of the rules breaks them.
    One test kills a Champion for real to prove that the rules are wired in.
"""

from __future__ import annotations

import random

import pytest

from aog.content.trait_pairs import TraitPairs
from aog.factories.champion_promoter import ChampionPromoter
from aog.systems.champions.champion_spoils import ChampionSpoils
from aog.systems.gear_traits.trait_reader import TraitReader
from aog.systems.spells.spell_learning import SpellLearning
from aog.systems.trade.hero_taste import HeroTaste

ROLLS = 400
WORN = (
    ("warrior", "hand1", "steel_sword@awakened3.dueling.str:2"),
    ("rogue", "hand1", "iron_dagger@awakened2.twisting.dex:1"),
    ("elementalist", "hand1", "yew_staff@awakened3.unmoving.int:2"),
    ("monk", "gloves", "linen_wraps@awakened2.tipsy.dex:1"),
    ("berserker", "hand1", "steel_axe~fire"),
)


@pytest.fixture(scope="module")
def taste(kit):
    learning = SpellLearning(kit.content, kit.rules.modifiers)
    return HeroTaste(kit.content, kit.rules.gear_rules, learning)


@pytest.fixture(scope="module")
def spoils(kit, taste):
    return ChampionSpoils(kit.content, kit.rules.loot.factory, taste)


def dressed(kit, class_key, slot="", key=""):
    hero = kit.world(3, class_key).player
    if key:
        hero.equipment.slots[slot] = key
    return hero


def rolls(spoils, hero, seed=5, floor=10):
    rng = random.Random(seed)
    return [spoils.pick(hero, floor, rng) for _ in range(ROLLS)]


def test_every_trait_pair_can_be_worn_together(kit):
    ranks, trinkets = kit.content.ranks.catalog, kit.content.trinkets.catalog
    kinds = {t.key: {t.kind} for t in trinkets.traits.values()}
    for item in (kit.content.item(keys[0]) for keys in kit.content.gear.keys.values()):
        for trait in ranks.traits_of(item):
            kinds.setdefault(trait.key, set()).add(item.kind)
    assert kit.content.pairs.partners
    for trait, partners in kit.content.pairs.partners.items():
        for partner in partners:
            assert trait in kit.content.pairs.of(partner)
            assert len(kinds[trait] | kinds[partner]) > 1, (trait, partner)


def test_misspelt_traits_stop_the_game():
    with pytest.raises(ValueError, match="fierry"):
        TraitPairs.build([{"one": ["fierry"], "other": ["smouldering"]}], {"smouldering"})


def test_the_reader_knows_elements_and_ignores_other_ranks(kit):
    reader = TraitReader(kit.content)
    assert reader.of("steel_axe~fire") == "fiery"
    assert reader.of("steel_sword@awakened3.dueling.str:2+1") == "dueling"
    assert reader.of("ruby_ring@magic3.frost:16.vit:3") == ""
    assert reader.of("steel_sword") == ""


def test_the_factory_makes_every_trait_on_request(kit):
    loot, reader, rng = kit.rules.loot.factory, TraitReader(kit.content), random.Random(2)
    catalogs = (kit.content.ranks.catalog, kit.content.trinkets.catalog)
    for trait in (key for catalog in catalogs for key in catalog.traits):
        for floor in (2, 10, 18):
            key = loot.with_trait(floor, trait, rng)
            assert kit.content.has_item(key) and reader.of(key) == trait


@pytest.mark.parametrize("class_key", ["warrior", "rogue", "elementalist", "monk"])
def test_most_champion_gear_suits_the_class_and_none_is_plain(kit, spoils, taste, class_key):
    hero = dressed(kit, class_key)
    found = rolls(spoils, hero)
    by_luck = [kit.rules.loot.factory.champion_gear(10, random.Random(i)) for i in range(ROLLS)]
    lucky = sum(taste.suits(hero, key) for key in by_luck) / ROLLS
    share = sum(taste.suits(hero, key) for key in found) / ROLLS
    assert abs(share - (0.75 + 0.25 * lucky)) < 0.07
    for key in found:
        assert kit.content.item(key).rank or "+" in key


@pytest.mark.parametrize("class_key, slot, key", WORN)
def test_half_of_the_awakened_gear_is_a_partner(kit, spoils, taste, class_key, slot, key):
    hero, reader = dressed(kit, class_key, slot, key), TraitReader(kit.content)
    worn, kind = reader.of(key), kit.content.item(key).kind
    awakened = [k for k in rolls(spoils, hero) if reader.of(k)]
    partners = [k for k in awakened if reader.of(k) in kit.content.pairs.of(worn)]
    assert 0.4 < len(partners) / len(awakened) < 0.7
    assert any(kit.content.item(k).kind != kind for k in partners)


def test_a_hero_without_traits_gets_normal_champion_gear(kit, spoils):
    hero = dressed(kit, "warrior")
    assert not any(TraitReader(kit.content).of(k) for k in hero.equipment.slots.values())
    assert len({TraitReader(kit.content).of(k) for k in rolls(spoils, hero)}) > 15


def test_the_weapon_on_the_back_counts_too(kit, spoils):
    hero, reader = dressed(kit, "warrior"), TraitReader(kit.content)
    hero.equipment.spare["hand1"] = "steel_sword@awakened3.dueling.str:2"
    awakened = [k for k in rolls(spoils, hero) if reader.of(k)]
    partners = [k for k in awakened if reader.of(k) in kit.content.pairs.of("dueling")]
    assert len(partners) / len(awakened) > 0.4


def test_a_real_kill_uses_the_rules_and_repeats_itself(kit, spoils):
    def fight(seed):
        world = kit.open_field(kit.world(seed))
        world.player.equipment.slots["hand1"] = "steel_sword@awakened3.dueling.str:2"
        world.floor_items.clear()
        orc = kit.place(world, "orc", (5, 5))
        ChampionPromoter(kit.content).crown(orc, 1, "vampiric", ())
        state = world.rng.getstate()
        kit.rules.combat._death.kill(world, orc, [])
        (key,) = world.floor_items.values()
        return world, state, key

    for seed in range(6):
        world, state, key = fight(seed)
        rng = random.Random()
        rng.setstate(state)
        assert key == spoils.pick(world.player, world.floor, rng)
        assert key == fight(seed)[2]
