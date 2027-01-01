"""
Classes or Structs:
    GuardTraits: How worn traits change the hits a hero takes.

Purpose:
    This module covers the traits that soften blows, and the one that makes them worse.
    Lonely rewards fighting one enemy at a time, and Braced rewards letting them come.
    Guardian is the safety net that saves a hero once on each floor.

Description:
    GuardTraits is a stateless rule Strategy that runs after Defense and resistances.
    Guardian remembers its floors in the StatusComponent, so taking the stairs never recharges it.
    A hit also arms the vengeful buff for the hero's next blow.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.derived_stats import DerivedStats
from aog.systems.faith.blessed_hide import BlessedHide
from aog.systems.trinkets.constants import DUG_IN, HEAVY_PART, VENGEFUL


class GuardTraits:
    @classmethod
    def soften(
        cls, world: World, player: Entity, damage: int, stats: DerivedStats, melee: bool
    ) -> int:
        if damage <= 0:
            return damage
        mods, buffs = stats.mods, player.status.buffs
        left = damage * (100 + mods.get(mk.RECKLESS_HARM)) / 100
        left *= 1 + mods.get(mk.THIN_SKINNED) / 100
        if mods.has(mk.LONELY) and cls._alone_with_one(world):
            left *= 1 - mods.get(mk.LONELY) / 100
        if melee and buffs.pop(DUG_IN, None) is not None:
            left *= 1 - mods.get(mk.BRACED) / 100
        if left * HEAVY_PART > stats.max_hp and cls._spend(world, player, stats, mk.GUARDIAN):
            left *= 1 - mods.get(mk.GUARDIAN) / 100
            world.log("Your amulet flares and takes half of the blow.")
        if mods.has(mk.VENGEFUL):
            buffs[VENGEFUL] = 1
        left = BlessedHide.soften(world, player, left, stats)
        return max(1, round(left))

    @staticmethod
    def _alone_with_one(world: World) -> bool:
        return sum(1 for monster in world.monsters() if world.spotted(monster)) == 1

    @staticmethod
    def _spend(world: World, player: Entity, stats: DerivedStats, trait: str) -> bool:
        """Use a trait that works once per floor; False when it is missing or already used."""
        mark = f"{trait}:{world.floor}"
        if not stats.mods.has(trait) or mark in player.status.spent:
            return False
        player.status.spent.add(mark)
        return True

    @classmethod
    def smoke_rises(cls, world: World, player: Entity, stats: DerivedStats) -> bool:
        """Whether a Smoky cape hides its badly hurt wearer now."""
        if not stats.mods.has(mk.SMOKY) or player.health.hp * HEAVY_PART >= stats.max_hp:
            return False
        if not any(world.spotted(monster) for monster in world.monsters()):
            return False
        return cls._spend(world, player, stats, mk.SMOKY)

    @staticmethod
    def wind_takes(world: World, stats: DerivedStats) -> bool:
        """Whether a Windswept cape blows an arrow off course."""
        chance = stats.mods.get(mk.WINDSWEPT)
        return chance > 0 and world.rng.random() * 100 < chance
