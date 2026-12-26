"""
Classes or Structs:
    AttackTraits: How worn traits change the damage a hero deals.

Purpose:
    This module covers the traits that make a hero hit harder.
    Reckless always helps, Crowded rewards standing in the thick of it, and Vengeful pays back.
    Thirsty turns crits into health.

Description:
    AttackTraits is a stateless rule Strategy used by OutgoingDamageRules and CombatSystem.
    Factors multiply, like every other damage bonus of the game.
    The vengeful buff is set by GuardTraits and spent together with the other one-hit buffs.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.derived_stats import DerivedStats
from aog.systems.trinkets.constants import VENGEFUL


class AttackTraits:
    @classmethod
    def factor(cls, world: World, player: Entity, stats: DerivedStats, weapon: bool) -> float:
        mods = stats.mods
        factor = 1 + mods.get(mk.RECKLESS) / 100
        if mods.has(mk.CROWDED):
            factor *= 1 + mods.get(mk.CROWDED) * cls._neighbours(world, player) / 100
        if weapon and VENGEFUL in player.status.buffs:
            factor *= 1 + mods.get(mk.VENGEFUL) / 100
        return factor

    @staticmethod
    def drink(stats: DerivedStats) -> int:
        """Health a crit gives back."""
        thirst = stats.mods.get(mk.THIRSTY)
        return max(1, stats.max_hp * thirst // 100) if thirst else 0

    @staticmethod
    def _neighbours(world: World, player: Entity) -> int:
        here = player.position
        return sum(1 for m in world.monsters() if m.position.distance_to(here) <= 1)
