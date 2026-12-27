"""
Classes or Structs:
    BlowHabits: How the main weapon and bare fists change the strength of a normal melee attack.

Purpose:
    This module holds the bonuses that depend on the moment of a blow.
    Daggers punish enemies that look away, and gloves punish those that can't move.
    A Rogue adds the dagger to their own backstab instead of multiplying both.

Description:
    BlowHabits is a stateless rule Strategy used by HabitStrike.
    Every method returns a factor for the damage of the blow.
    Fist habits only count while the hero really fights with bare hands.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.derived_stats import DerivedStats
from aog.systems.traits.outgoing_damage_rules import OutgoingDamageRules

HELD = ("frozen", "rooted")


class BlowHabits:
    @classmethod
    def factor(cls, player: Entity, target: Entity, stats: DerivedStats, riposte: bool) -> float:
        factor = cls._stab(player, target, stats)
        if riposte:
            factor *= 1 + stats.mods.get(mk.DUELING) / 100
        if stats.martial and cls.is_helpless(target):
            factor *= 1 + stats.mods.get(mk.FIST_GRIP) / 100
        return factor

    @staticmethod
    def _stab(player: Entity, target: Entity, stats: DerivedStats) -> float:
        mods = stats.mods
        if not mods.has(mk.STAB) or not OutgoingDamageRules.is_unaware(player, target):
            return 1.0
        worth = 200 if target.awareness.wary else 100
        usual = 1 + mods.get(mk.BACKSTAB) / worth
        return (usual + mods.get(mk.STAB) / worth) / usual

    @staticmethod
    def is_helpless(target: Entity) -> bool:
        """Frozen, rooted, or stunned, which leaves a monster in debt with its time."""
        return target.energy.energy < 0 or any(key in target.status.buffs for key in HELD)
