"""
Classes or Structs:
    None

Purpose:
    This module tests values, gold, buying and the thieves that take gold.
    A purchase has to survive rewinds and saves exactly like any other action.
    A bought Time Sand must never pay for itself.

Description:
    Most tests put a shop with known goods right beside the hero on the first floor.
    The timeline runs real commands, so replays are checked with the world's fingerprint.
    The seeds are fixed, so a failure always looks the same.
"""

from __future__ import annotations

import numpy as np
import pytest

from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.ai.constants import STOP_DONE
from aog.core.trinket_key import TrinketKey
from aog.ecs.shop import Shop
from aog.timeline.timeline import Timeline
from aog.timeline.world_fingerprint import WorldFingerprint

LEGEND = TrinketKey("ruby_ring", "legendary", 2, (("str", 2),), "abc").text
MAGIC_RING = TrinketKey("ruby_ring", "magic", 2, (("fire", 6), ("str", 1))).text
GOODS = ("scroll_blink", "iron_sword", "time_sand", "potion_healing")


@pytest.fixture
def shopping(kit) -> Timeline:
    timeline = kit.timeline(3)
    world = timeline.world
    kit.clear_monsters(world)
    world.gold_piles.clear()
    world.gold = 500
    x, y = world.player.position.point
    world.shops = {(x + 1, y): Shop("variety", GOODS)}
    return timeline


def spot(timeline: Timeline) -> tuple[int, int]:
    return next(iter(timeline.world.shops))


def buy(kit, timeline: Timeline, index: int) -> bool:
    return kit.step(timeline, "buy", *spot(timeline), index) is not None


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("iron_sword", 60),
        ("iron_sword+2", 160),
        ("iron_axe~fire", 300),
        ("potion_healing", 60),
        ("potion_healing*3", 60),
        ("arrows", 30),
        ("time_sand", 120),
        ("tome_blood_lance", 80),
        ("potion_sloth", 0),
    ],
)
def test_values_follow_tier_rank_and_enchantment(kit, key, value):
    assert kit.rules.trade.appraiser.value(key) == value


def test_small_pieces_are_cheaper_and_ranks_multiply(kit):
    content, appraiser = kit.content, kit.rules.trade.appraiser
    assert appraiser.value(LEGEND) == 450
    assert appraiser.value(MAGIC_RING) == 90
    tiers = {i.tier: appraiser.value(i.key) for i in content.items.values() if i.base == "sword"}
    assert [tiers[tier] for tier in sorted(tiers)] == list(content.shops.values.tiers)


def test_everything_with_a_fixed_price_exists(kit):
    priced = kit.content.shops.values.items
    assert all(key in kit.content.items for key in priced)
    unpriced = {k for k in kit.content.consumable_keys if k not in priced}
    useful = {k for k in unpriced if not kit.content.item(k).harmful and "tome" not in k}
    assert useful <= {"scroll_acquirement"}


def test_walking_over_gold_takes_it_without_a_key_press(kit):
    timeline = kit.timeline(3)
    world = timeline.world
    x, y = world.player.position.point
    step = next(
        (dx, dy)
        for dx in (-1, 0, 1)
        for dy in (-1, 0, 1)
        if (dx or dy) and world.game_map.walkable[x + dx, y + dy]
    )
    world.gold_piles[(x + step[0], y + step[1])] = 25
    assert kit.step(timeline, "move", *step) is not None
    assert timeline.world.gold == 25
    timeline.rewind()
    assert timeline.world.gold == 0 and 25 in timeline.world.gold_piles.values()


def test_auto_explore_walks_to_gold_but_never_waits_on_it(kit):
    world = kit.open_field(kit.world(3))
    world.floor_items.clear()
    x, y = world.player.position.point
    explored = np.ones_like(world.visible)
    world.gold_piles = {(x + 3, y): 5}
    assert AutoExploreStrategy().decide(world, explored, set()).direction[0] == 1
    world.gold_piles = {(x, y): 5}
    assert AutoExploreStrategy().decide(world, explored, set()).stop_reason == STOP_DONE


def test_gold_in_a_coffin_waits_for_the_lid(kit):
    world = kit.world(3)
    x, y = world.player.position.point
    world.coffins[(x + 1, y)] = ""
    world.gold_piles[(x + 1, y)] = 40
    assert kit.rules.coffins.open(world, (x + 1, y), [])
    assert world.gold == 40 and (x + 1, y) not in world.gold_piles


def test_buying_takes_gold_and_no_time_and_a_rewind_undoes_it(kit, shopping):
    kit.step(shopping, "wait")
    turn = shopping.world.turn
    assert buy(kit, shopping, 1)
    world = shopping.world
    assert world.gold == 440 and world.turn == turn
    assert "iron_sword" in world.player.inventory.cells
    assert world.shops[spot(shopping)].goods == ("scroll_blink", "", "time_sand", "potion_healing")
    assert not buy(kit, shopping, 1)
    shopping.rewind()
    world = shopping.world
    assert world.gold == 500 and "iron_sword" not in world.player.inventory.cells
    assert world.shops[spot(shopping)].goods == GOODS


def test_a_bought_time_sand_is_final(kit, shopping):
    kit.step(shopping, "wait")
    assert not buy(kit, shopping, 2)  # three Sands are the most the hero can hold
    shopping.owned_sand = 1
    assert buy(kit, shopping, 2)
    assert shopping.owned_sand == 2 and shopping.world.gold == 380
    assert not shopping.can_rewind()
    kit.step(shopping, "wait")
    assert shopping.can_rewind() and shopping.rewind()
    assert not shopping.can_rewind() and shopping.world.gold == 380


def test_refusals_name_the_reason(kit, shopping):
    world, trade = shopping.world, kit.rules.trade
    here = spot(shopping)
    world.gold = 50
    assert trade.refusal(world, here, 1) == "You need 10 more gold"
    world.gold = 500
    cells = world.player.inventory.cells
    cells[:] = ["rusty_sword"] * len(cells)
    assert trade.refusal(world, here, 1) == "Your bag is full"
    assert trade.refusal(world, here, 2) is None
    cells[0] = "potion_healing"
    assert trade.refusal(world, here, 3) is None
    enemy = kit.spawn(world, "goblin", 1)
    enemy.awareness.notice(world.player.position.point)
    assert trade.refusal(world, here, 3) == "Not with an enemy after you"
    world.entities.remove(enemy)
    world.player.position.move_to(here[0] - 4, here[1])
    assert trade.refusal(world, here, 1) == "No merchant here"


def test_looking_at_a_shop_identifies_its_potions(kit, shopping):
    world = shopping.world
    world.identification.known.clear()
    assert kit.step(shopping, "look_over", *spot(shopping)) is not None
    assert {"scroll_blink", "potion_healing"} <= shopping.world.identification.known
    assert kit.step(shopping, "look_over", *spot(shopping)) is None


def test_a_saved_run_keeps_gold_goods_and_sands(kit):
    """The shop stands on a real floor here, so even a full replay has to find it."""
    timeline = kit.timeline(5)
    for _ in range(3):
        kit.step(timeline, "wait")
    kit.play(timeline, 60, seed=4)
    again = kit.serializer.restore(kit.serializer.to_record(timeline))
    assert WorldFingerprint.of(again.world) == WorldFingerprint.of(timeline.world)
    replayed = kit.timeline(5)
    for record in timeline.journal:
        kit.step(replayed, *record)
    assert WorldFingerprint.of(replayed.world) == WorldFingerprint.of(timeline.world)


def test_a_purchase_is_in_the_save(kit, shopping):
    kit.step(shopping, "wait")
    shopping.owned_sand = 1
    assert buy(kit, shopping, 2) and buy(kit, shopping, 0)
    again = kit.serializer.restore(kit.serializer.to_record(shopping))
    assert WorldFingerprint.of(again.world) == WorldFingerprint.of(shopping.world)
    assert again.owned_sand == 2 and again.world.gold == 280
    assert again.world.shops == shopping.world.shops


def test_shops_and_gold_stay_when_the_hero_leaves_the_floor(kit, shopping):
    assert buy(kit, shopping, 1)
    world = shopping.world
    world.gold_piles[(1, 1)] = 9
    shops = dict(world.shops)
    kit.rules.floors.enter(world, 2)
    assert world.shops != shops and world.gold == 440
    kit.rules.floors.enter(world, 1, arriving_from_below=True)
    assert world.shops == shops and world.gold_piles[(1, 1)] == 9


@pytest.mark.parametrize(("carried", "taken"), [(90, 30), (50, 16), (49, 0)])
def test_a_thief_takes_a_third_and_drops_it_when_slain(kit, carried, taken):
    world = kit.world(3)
    kit.clear_monsters(world)
    world.gold = carried
    thief = kit.spawn(world, "goblin_pickpocket")
    assert kit.rules.gold.steal(world, thief, []) is bool(taken)
    assert (world.gold, thief.monster.purse) == (carried - taken, taken)
    assert thief.monster.laden is bool(taken)
    world.gold_piles.clear()
    kit.rules.combat._death.kill(world, thief, [])
    assert world.gold_piles.get(thief.position.point, 0) == taken


def test_a_thief_with_gold_leaves_the_bag_alone(kit):
    for seed in range(30):
        world = kit.world(seed)
        kit.clear_monsters(world)
        world.gold = 90
        kit.put(world, "iron_sword")
        world.player.health.hp = 10**4
        thief = kit.spawn(world, "goblin_pickpocket")
        thief.awareness.notice(world.player.position.point)
        for _ in range(8):
            kit.perform(world, "wait")
        if world.gold < 90:
            assert world.gold == 60 and "iron_sword" in world.player.inventory.cells
            assert not thief.monster.carried
            return
    raise AssertionError("no thief ever landed a hit")
