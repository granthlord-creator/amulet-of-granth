"""
Classes or Structs:
    None

Purpose:
    This module tests that every character number can be traced to its sources.
    The parts shown on the character sheet must add up to the real number.
    Class, level, gear and magic bonuses must never be mixed together.

Description:
    Random gear and buffs are put on both classes and every breakdown is summed.
    The totals are compared with StatsSystem, which stays the authority.
    Single cases check that each bonus lands under the right kind of source.
"""

from __future__ import annotations

import random

from aog.content.constants import STATS
from aog.systems.constants import BUFFS
from aog.systems.stat_breakdown_system import COMBAT_STATS
from aog.systems.stat_source import CLASS, GEAR, LEVEL, MAGIC


def test_sources_always_add_up_to_the_real_number(kit):
    rng = random.Random(5)
    gear = [item for item in kit.content.items.values() if not item.consumable]
    worlds = [kit.world(1, "warrior"), kit.world(1, "rogue")]
    for round_number in range(60):
        world = worlds[round_number % 2]
        player = world.player
        player.progression.level = rng.randint(1, 30)
        player.equipment.slots.clear()
        for item in rng.sample(gear, 12):
            suffix = rng.choice(("", "+2", "+5"))
            player.equipment.slots[rng.choice(item.slots)] = item.key + suffix
        player.status.buffs = {key: 5 for key in BUFFS if rng.random() < 0.5}
        derived = kit.rules.stats.derive(player)
        for key in (*STATS, *COMBAT_STATS):
            parts = kit.rules.breakdown.breakdown(world, key)
            assert sum(source.amount for source in parts.sources) == parts.total, key
        assert kit.rules.breakdown.breakdown(world, "damage").total == derived.phys_min
        limits = [
            source.label
            for key in ("max_hp", "damage", "elemental", "defense", "attack_time", "max_sand")
            for source in kit.rules.breakdown.breakdown(world, key).sources
        ]
        assert "Limit reached" not in limits, round_number


def test_each_bonus_is_listed_under_its_own_source(kit):
    world = kit.world(1, "rogue")
    player = world.player
    player.progression.stats["dex"] += 2
    player.progression.level = 4
    player.progression.stats["str"] += 1
    player.progression.stats["vit"] += 1
    player.status.buffs["haste"] = 3
    dexterity = kit.rules.breakdown.breakdown(world, "dex")
    assert dexterity.amount(CLASS) == kit.content.classes["rogue"].stats["dex"]
    assert dexterity.amount(LEVEL) == 2
    assert dexterity.amount(GEAR) == 4
    assert kit.rules.breakdown.breakdown(world, "vit").amount(MAGIC) == 1
    assert kit.rules.breakdown.breakdown(world, "spd").amount(MAGIC) == 5
