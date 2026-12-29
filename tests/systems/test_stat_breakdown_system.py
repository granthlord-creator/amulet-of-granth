"""
Classes or Structs:
    None

Purpose:
    This module checks that the character sheet explains its numbers honestly.
    The listed sources must add up to the real stat for every race, class, perk and item.
    Race, class, level, perk, gear and magic bonuses must land in their own column.

Description:
    Heroes with random races, classes, perks, gear and spell effects are built from the content.
    Every breakdown is compared with the StatsSystem and the RangedSystem.
    A fixed random seed keeps the test repeatable.
"""

from __future__ import annotations

import random

from aog.content.constants import RESIST_NAMES, STATS
from aog.ecs.world import World
from aog.factories.player_factory import PlayerFactory
from aog.systems.combat_stat_sources import COMBAT_STATS
from aog.systems.constants import BUFFS
from aog.systems.stat_source import CLASS, GEAR, LEVEL, MAGIC, PERK, RACE

CAPPED = frozenset({"crit", "dodge", "stealth", *STATS, *RESIST_NAMES})
LIMITS = frozenset({"Limit reached", "Cannot go lower"})


def random_hero(kit, world: World, rng: random.Random) -> None:
    """Swap a new random hero into the shared world, because building a world is slow."""
    content = kit.content
    choice = rng.choice(list(content.classes)), rng.choice(list(content.races))
    player = PlayerFactory(content).create(*choice)
    player.position = world.player.position
    world.entities[world.entities.index(world.player)] = player
    assert world.player is player
    player.progression.level = rng.randint(1, 30)
    for key in rng.sample(list(content.perks), rng.randint(0, 6)):
        kit.rules.perks.apply(world, content.perks[key])
    gear = [item for item in content.items.values() if not item.consumable]
    if rng.random() < 0.8:
        player.equipment.slots.clear()
        for item in rng.sample(gear, 12):
            suffix = "" if item.is_ammo else rng.choice(("", "+2", "+5"))
            player.equipment.slots[rng.choice(item.slots)] = item.key + suffix
    player.status.buffs = {key: 5 for key in BUFFS if rng.random() < 0.3}


def test_sources_always_add_up_to_the_real_number(kit):
    rng, shots, world = random.Random(5), 0, kit.world(1)
    for _ in range(300):
        random_hero(kit, world, rng)
        player, explain = world.player, kit.rules.breakdown.breakdown
        derived = kit.rules.stats.derive(player)
        for key in (*STATS, *COMBAT_STATS, *RESIST_NAMES):
            parts = explain(world, key)
            assert sum(source.amount for source in parts.sources) == parts.total, key
            if key not in CAPPED:
                assert not LIMITS & {source.label for source in parts.sources}, (key, parts)
        assert explain(world, "damage").total == derived.phys_min
        assert explain(world, "max_mana").total == kit.rules.mana.max_mana(player)
        shots += explain(world, "shot").total > 0
    assert shots


def test_each_bonus_is_listed_under_its_own_source(kit):
    world = kit.world(1, "rogue", "high_elf")
    player, classes = world.player, kit.content.classes
    kit.rules.perks.apply(world, kit.content.perks["nimble"])
    player.progression.level = 4
    world.stat_points = 3
    for key in ("dex", "dex", "str"):
        assert kit.rules.level_ups.choose(world, key)
    player.progression.stats["vit"] += 1
    player.status.buffs["haste"] = 3
    player.equipment.slots["cape"] = "smoke_shroud"
    dexterity = kit.rules.breakdown.breakdown(world, "dex")
    assert dexterity.amount(RACE) == kit.content.races["high_elf"].stats["dex"] == 2
    assert dexterity.amount(CLASS) == classes["rogue"].stats["dex"]
    assert dexterity.amount(LEVEL) == 2
    assert dexterity.amount(PERK) == 2
    assert dexterity.amount(GEAR) == kit.content.items["smoke_shroud"].stats["dex"]
    assert kit.rules.breakdown.breakdown(world, "vit").amount(RACE) == -1
    assert kit.rules.breakdown.breakdown(world, "vit").amount(MAGIC) == 1
    assert kit.rules.breakdown.breakdown(world, "spd").amount(MAGIC) == 5
    assert kit.rules.breakdown.breakdown(world, "max_hp").amount(RACE) < 0
    assert kit.rules.breakdown.breakdown(world, "crit").amount(RACE) == 5


def test_gauntlets_explain_how_much_harder_fists_hit(kit):
    world = kit.world(1, "monk")
    world.player.equipment.slots = {"gloves": "iron_gauntlets"}
    parts = kit.rules.breakdown.breakdown(world, "damage")
    amounts = {source.label: source.amount for source in parts.sources}
    assert amounts["Weight of your gloves"] > 0 and not LIMITS & set(amounts)
