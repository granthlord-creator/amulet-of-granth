"""
Classes or Structs:
    None

Purpose:
    This module tests what spells cost and when they are refused.
    Most spells spend mana that regenerates, while blood spells spend health.
    Cooldowns and gear requirements such as Fire Arrow's bow must refuse a cast.

Description:
    Tests use an open field world and the SpellRegistry and ManaSystem from the GameKit rules.
    A temporary bow template is added to the content to test the bow requirement.
    Refused casts must leave the world unchanged and return no events.
"""

from __future__ import annotations

from aog.content.item_template import ItemTemplate


def setup(kit, key: str, class_key: str = "alchemist"):
    world = kit.open_field(kit.world(4, class_key))
    world.player.progression.stats["int"] += 30
    world.player.mana.current = world.player.mana.maximum = kit.rules.mana.max_mana(world.player)
    world.player.spellbook.learn(key)
    goblin = kit.place(world, "hunter", (world.player.position.x + 3, world.player.position.y))
    return world, goblin.position.point


def test_mana_is_spent_and_refused_when_short(kit):
    world, tile = setup(kit, "frost_bolt")
    mana = kit.rules.mana
    full = mana.current(world.player)
    assert full == mana.max_mana(world.player) > 0
    assert kit.perform(world, "cast", "frost_bolt", *tile) is not None
    assert mana.current(world.player) < full
    world.cooldowns["frost_bolt"] = 0
    world.player.mana.current = 1
    reason = kit.rules.spells.unavailable(world, world.player, "frost_bolt", tile)
    assert reason == "Not enough mana"
    assert kit.perform(world, "cast", "frost_bolt", *tile) is None


def test_mana_regenerates_every_turn(kit):
    world, _ = setup(kit, "frost_bolt")
    mana = kit.rules.mana
    world.player.mana.current = 0
    world.player.mana.maximum = mana.max_mana(world.player)
    per_turn = mana.regen_per_turn(world.player)
    assert per_turn > 0
    for _ in range(3 * 100 // per_turn + 1):
        kit.perform(world, "wait")
    assert mana.current(world.player) >= 3


def test_blood_spells_cost_health_not_mana(kit):
    world, tile = setup(kit, "sanguine_siphon")
    player, mana = world.player, kit.rules.mana
    player.health.hp = kit.rules.stats.max_hp(player)
    before_mana = mana.current(player)
    cost = kit.rules.spells.costs.blood_cost(player, kit.content.spells["sanguine_siphon"])
    events = kit.perform(world, "cast", "sanguine_siphon", *tile)
    assert events is not None and cost > 0
    assert mana.current(player) == before_mana
    world.cooldowns["sanguine_siphon"] = 0
    player.health.hp = 1
    assert kit.perform(world, "cast", "sanguine_siphon", *tile) is None


def test_cooldown_blocks_a_second_cast(kit):
    world, tile = setup(kit, "conflagrate")
    assert kit.perform(world, "cast", "conflagrate", *tile) is not None
    assert kit.rules.spells.unavailable(world, world.player, "conflagrate") == "Not ready"


def test_unknown_spells_cannot_be_cast(kit):
    world, tile = setup(kit, "firebolt")
    assert kit.perform(world, "cast", "inferno", *tile) is None


def test_fire_arrow_needs_a_bow(kit):
    world, tile = setup(kit, "fire_arrow", "warrior")
    spells, items = kit.rules.spells, kit.content.items
    assert spells.unavailable(world, world.player, "fire_arrow", tile) == "Needs a bow"
    bow = ItemTemplate("test_bow", "Test Bow", "weapon", "longbow", (200, 200, 200))
    xbow = ItemTemplate("test_xbow", "Test Crossbow", "weapon", "crossbow", (200, 200, 200))
    items["test_bow"], items["test_xbow"] = bow, xbow
    try:
        world.player.equipment.slots["hand1"] = "test_xbow"
        assert spells.unavailable(world, world.player, "fire_arrow", tile) == "Needs a bow"
        world.player.equipment.slots["hand1"] = "test_bow"
        assert spells.unavailable(world, world.player, "fire_arrow", tile) is None
        world.player.progression.stats["int"] = 20
        world.player.equipment.slots.pop("armor", None)
        hunter = world.blocker_at(*tile)
        assert kit.perform(world, "cast", "fire_arrow", *tile) is not None
        assert hunter.health.hp < hunter.health.base_max_hp
    finally:
        del items["test_bow"], items["test_xbow"]


def test_a_fresh_elementalist_waits_long_for_mana(kit):
    world = kit.world(4, "elementalist")
    assert 14 <= kit.rules.mana.regen_per_turn(world.player) <= 19
