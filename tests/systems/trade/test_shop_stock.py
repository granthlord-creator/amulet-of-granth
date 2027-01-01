"""
Classes or Structs:
    None

Purpose:
    This module tests where shops and gold lie and what the shelves hold.
    A merchant nobody can reach, or a shelf full of useless things, would waste a whole shop.
    The amount of gold is checked too, because the economy depends on it.

Description:
    One fixture builds the Dungeon for several heroes and shares it between the tests.
    The Crypts are built once without playing through the Dungeon.
    The seeds are fixed, so the numbers never change by luck.
"""

from __future__ import annotations

from collections import Counter

import pytest

from aog.content.shop_book import TIME_SAND
from aog.factories.shop_placer import ShopPlacer
from aog.factories.shop_planner import ShopPlanner
from aog.world.prop_type import PropType

HEROES = (
    ("warrior", "human"),
    ("monk", "minotaur"),
    ("berserker", "orc"),
    ("elementalist", "high_elf"),
    ("ranger", "halfling"),
    ("blood_warlock", "vampire"),
)
CRYPTS = ("crypt_tombs", "crypt_chapels", "crypt_royal")


@pytest.fixture(scope="module")
def worlds(kit):
    return [kit.world(seed, *hero) for seed, hero in enumerate(HEROES, start=20)]


def shops(world):
    return [(n, f, s, shop) for n, f in world.floors.items() for s, shop in f.shops.items()]


def test_a_branch_has_a_few_different_shops_and_none_on_boss_floors(kit):
    planner, seen = ShopPlanner(kit.content), Counter()
    for seed in range(300):
        dungeon, crypts = planner.plan(seed, 1), planner.plan(seed, 20)
        assert 2 <= len(dungeon) <= 4 and 1 <= len(crypts) <= 3
        for plan in (dungeon, crypts):
            assert len(set(plan.values())) == len(plan)
            assert not any(kit.content.boss_on(floor) or floor < 3 for floor in plan)
        assert all(planner.on_floor(seed, floor) == kind for floor, kind in dungeon.items())
        seen.update(dungeon.values())
    assert set(seen) == set(kit.content.shops.kinds)
    assert seen["variety"] == max(seen.values())


def test_every_planned_shop_can_be_reached_and_blocks_nothing(kit, worlds):
    planner = ShopPlanner(kit.content)
    for world in worlds:
        assert {n: shop.kind for n, _, _, shop in shops(world)} == planner.plan(world.seed, 1)
        for _, floor, spot, _ in shops(world):
            game_map, front = floor.game_map, ShopPlacer.front(spot)
            assert game_map.prop[spot] == PropType.MERCHANT and not game_map.walkable[spot]
            assert game_map.transparent[spot]
            assert game_map.distances_from(*game_map.start)[front] < 10**6


def test_shelves_hold_the_right_number_of_different_goods(kit, worlds):
    for world in worlds:
        for _, _, _, shop in shops(world):
            kind = kit.content.shops.kinds[shop.kind]
            assert len(shop.goods) == sum(kind.shelves.values())
            assert len(set(shop.goods)) == len(shop.goods)
            assert (TIME_SAND in shop.goods) == (shop.kind == "variety")


def test_half_of_the_goods_suit_the_hero_and_something_is_cheap(kit, worlds):
    taste, appraiser = kit.rules.floors._founder._stocker._taste, kit.rules.trade.appraiser
    for world in worlds:
        for _, _, _, shop in shops(world):
            goods = [key for key in shop.goods if key != TIME_SAND]
            assert sum(taste.suits(world.hero, key) for key in goods) * 2 >= len(goods)
            assert min(map(appraiser.value, goods)) <= kit.content.shops.cheap
            assert all(appraiser.value(key) > 0 for key in goods)
            assert "scroll_acquirement" not in goods


def test_taste_knows_classes_and_races(kit):
    taste = kit.rules.floors._founder._stocker._taste
    monk = kit.world(1, "monk", "minotaur").hero
    assert taste.suits(monk, "oak_staff") and not taste.suits(monk, "iron_sword")
    assert not taste.suits(monk, "iron_helm")
    berserker = kit.world(1, "berserker", "human").hero
    assert taste.suits(berserker, "iron_axe") and not taste.suits(berserker, "iron_buckler")


def test_gold_follows_the_budget_and_lies_where_it_can_be_found(kit, worlds):
    budget = kit.content.shops.gold
    for world in worlds:
        for number, floor in world.floors.items():
            total = sum(floor.gold.values())
            if kit.content.boss_on(number):
                assert not total
                continue
            usual = budget.base + budget.per_floor * number
            assert usual * 0.79 <= total <= usual * 1.21
            assert len(floor.gold) in budget.piles and min(floor.gold.values()) > 0
            reach = floor.game_map.distances_from(*floor.game_map.start)
            for spot in floor.gold:
                assert spot in floor.coffins or reach[spot] < 10**6
                assert spot not in floor.items


def test_the_crypts_hide_gold_in_coffins_and_have_shops(kit):
    world = kit.world(21)
    floors = {}
    for stage in CRYPTS:
        floors |= kit.rules.floors._dungeon.build_biome(21, stage, set())
    kit.rules.floors._founder.found(21, world.hero, floors)
    assert any(floor.shops for floor in floors.values())
    hidden = [s for floor in floors.values() for s in floor.gold if s in floor.coffins]
    assert hidden
    for floor in floors.values():
        sleepers = {m.position.point for m in floor.monsters}
        assert not any(s in sleepers for s in floor.gold if s in floor.coffins)
