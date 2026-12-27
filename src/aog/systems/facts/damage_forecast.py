"""
Classes or Structs:
    DamageForecast: Tells how much damage a hero deals before a target is known.

Purpose:
    This module turns the hero's stats into the damage numbers of tooltips.
    Traits, wounds, buffs and gear all count, so the number is the one that will be dealt.
    Only what depends on the enemy is left out, such as Defense, backstabs and crits.

Description:
    DamageForecast repeats the order in which CombatSystem and MissileStrike round their numbers.
    Blows and shots are ranges because they roll up to two more, and magic is a single number.
    It only reads the world, so asking never costs a random number.
"""

from __future__ import annotations

from aog.content.spell_template import SpellTemplate
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import OPENING_BLOW_PCT
from aog.systems.crafts.blood_price import BloodPrice
from aog.systems.crafts.constants import OPENING
from aog.systems.crafts.fury import FuryRules
from aog.systems.crafts.mutagen_rules import MutagenRules
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.habits.spell_habits import SpellHabits
from aog.systems.stats_system import StatsSystem
from aog.systems.trinkets.attack_traits import AttackTraits

ROLL = 2


class DamageForecast:
    def __init__(self, stats: StatsSystem) -> None:
        self.stats = stats

    @staticmethod
    def span(low: int, high: int) -> str:
        return str(low) if low == high else f"{low}-{high}"

    def boost(self, world: World, player: Entity, weapon: bool) -> float:
        """Everything that makes this hero hit harder or softer, whoever the target is."""
        stats = self.stats.derive(player)
        factor = max(0.0, 1 + stats.damage_pct / 100)
        factor *= AttackTraits.factor(world, player, stats, weapon)
        if weapon:
            # The hero stands in for an enemy without any weakness.
            factor *= SetupTraits.weapon_factor(player, player, stats.mods)
        factor *= 1 + FuryRules.pct(world, player, stats) / 100
        if weapon and OPENING in player.status.buffs:
            factor *= 1 + OPENING_BLOW_PCT / 100
        return factor

    def blow(self, world: World, player: Entity, multiplier: float = 1.0) -> str:
        """The damage of a melee hit, with the elemental damage of the gear."""
        stats = self.stats.derive(player)
        multiplier *= MutagenRules.factor(player, stats)
        factor = self.boost(world, player, weapon=True)
        steady = SetupTraits.show(stats.mods, crit=False)
        low, high = (
            max(1, round(int((stats.phys_min + roll) * multiplier * factor) * steady))
            + stats.elemental
            for roll in (0, ROLL)
        )
        return self.span(low, high)

    def missile(
        self, world: World, player: Entity, power: int, share: float = 1.0, roll: int = ROLL
    ) -> str:
        """The damage of an arrow, a bolt or a knife of this power."""
        factor = self.boost(world, player, weapon=True)
        steady = SetupTraits.show(self.stats.derive(player).mods, crit=False)
        low, high = (
            max(1, round(int((power + extra) * share * factor) * steady)) for extra in (0, roll)
        )
        return self.span(low, high)

    def magic(self, world: World, player: Entity, amount: int) -> int:
        """What is left of magic damage that Intelligence and level have already raised."""
        return max(1, int(amount * self.boost(world, player, weapon=False)))

    def spell(
        self, world: World, player: Entity, template: SpellTemplate, power: int, bonus: int = 0
    ) -> int:
        """The damage of one step of a spell, with a bonus in percent for a fitting target."""
        amount = self.scaled(player, template, power) * (100 + bonus) // 100
        return self.magic(world, player, BloodPrice.raised(player, self.stats, amount))

    def scaled(self, player: Entity, template: SpellTemplate, power: int) -> int:
        """The strength of burns, shields and healing, which nothing but wits can raise."""
        if power <= 0:
            return 0
        taste = SpellHabits.school_pct(self.stats.modifiers.of(player), template.schools)
        return max(1, power * (self.stats.ability_pct(player) * taste // 100) // 100)
