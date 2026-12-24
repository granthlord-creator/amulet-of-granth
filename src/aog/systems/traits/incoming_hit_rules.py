"""
Classes or Structs:
    IncomingHitRules: Decides how a monster's blow or spell lands on the player given their traits.

Purpose:
    This module holds the race, class and perk rules that protect the player.
    Stone and mist forms, luck, dodging, shield blocks and elemental resistances are all here.
    Defense stops physical harm and resistances stop elemental harm, never the other way round.

Description:
    IncomingHitRules is a Strategy used by CombatSystem and SpellHarm when a monster attacks.
    The avoid method returns a log line when the blow misses and None when it lands.
    The blow method splits an elemental monster's hit into a physical and an elemental half.
"""

from __future__ import annotations

import random

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.constants import IMMUNE
from aog.systems.defense_rules import DefenseRules
from aog.systems.derived_stats import DerivedStats


class IncomingHitRules:
    @staticmethod
    def avoid(
        rng: random.Random, monster: Entity, player: Entity, stats: DerivedStats
    ) -> str | None:
        buffs = player.status.buffs
        if "statue" in buffs:
            return f"The {monster.name}'s blow glances off your stone body."
        if "mist" in buffs:
            return f"The {monster.name} swipes through mist."
        if rng.random() * 100 < stats.mods.get(mk.LUCK):
            return f"Lucky! The {monster.name} stumbles and misses."
        if rng.random() * 100 < ChampionRules.dodge(monster, stats.dodge):
            return f"You dodge the {monster.name}."
        if IncomingHitRules.blocks(rng, stats):
            return f"You block the {monster.name} with your shield."
        return None

    @staticmethod
    def blocks(rng: random.Random, stats: DerivedStats) -> bool:
        """Whether a shield stops an arrow; heroes without one never use a dice roll."""
        return bool(stats.block) and rng.random() * 100 < stats.block

    @staticmethod
    def blow(damage: int, element: str, stats: DerivedStats) -> int:
        """A melee hit after protection; an elemental monster's blow is half physical."""
        if element not in stats.resists:
            return DefenseRules.hit(damage, stats.defense)
        half = damage / 2
        burnt = half * (100 - stats.resists[element]) / 100
        return max(1, round(DefenseRules.left(half, stats.defense) + burnt))

    @staticmethod
    def resist_element(damage: int, element: str, stats: DerivedStats) -> int:
        """Damage left after the matching resistance; weaknesses are negative resistances."""
        resist = stats.resists.get(element, 0)
        if resist >= IMMUNE:
            return 0
        return max(1, round(damage * (100 - resist) / 100))

    @classmethod
    def lingering(cls, power: int, kind: str, player: Entity, stats: DerivedStats) -> int:
        """Strength left of a spell's damage over time, by what kind of harm it is."""
        if kind == "burn":
            return cls.resist_element(power, "fire", stats)
        if kind == "venom":
            return cls.poison_stacks(power, player, stats)
        if kind == "blood":
            return cls.bleed_stacks(power, stats)
        return power

    @staticmethod
    def poison_stacks(amount: int, player: Entity, stats: DerivedStats) -> int:
        if "iron_will" in player.status.buffs:
            return 0
        return amount * (100 - stats.resists["venom"]) // 100

    @staticmethod
    def bleed_stacks(amount: int, stats: DerivedStats) -> int:
        resist = min(100, stats.mods.get(mk.BLEED_RESIST))
        return amount * (100 - resist) // 100
