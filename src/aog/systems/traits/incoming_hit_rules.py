"""
Classes or Structs:
    IncomingHitRules: Decides how a monster's blow or spell lands on the player given their traits.

Purpose:
    This module holds the race, class and perk rules that protect the player.
    Stone and mist forms, luck, dodging, shield blocks and elemental resistances are all here.
    Poison and bleed resistance scale the stacks a monster's bite would add.

Description:
    IncomingHitRules is a Strategy used by CombatSystem and SpellHarm when a monster attacks.
    The avoid method returns a log line when the blow misses and None when it lands.
    The mitigate and status methods scale damage and stacks by the summed modifiers.
"""

from __future__ import annotations

import random

from aog.content import modifier_keys as mk
from aog.content.monster_template import MonsterTemplate
from aog.ecs.entity import Entity
from aog.systems.champions.champion_rules import ChampionRules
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
        if stats.block and rng.random() * 100 < stats.block:
            return f"You block the {monster.name} with your shield."
        return None

    @staticmethod
    def mitigate(damage: int, template: MonsterTemplate, stats: DerivedStats) -> int:
        return IncomingHitRules.resist_element(damage, template.element, stats)

    @staticmethod
    def resist_element(damage: int, element: str, stats: DerivedStats) -> int:
        """Damage left after the matching resistance; weaknesses are negative resistances."""
        resist_key = mk.RESIST_BY_ELEMENT.get(element)
        if resist_key is None:
            return damage
        resist = min(100, stats.mods.get(resist_key))
        if resist >= 100:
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
        resist = min(100, stats.mods.get(mk.POISON_RESIST))
        return amount * (100 - resist) // 100

    @staticmethod
    def bleed_stacks(amount: int, stats: DerivedStats) -> int:
        resist = min(100, stats.mods.get(mk.BLEED_RESIST))
        return amount * (100 - resist) // 100
