"""
Classes or Structs:
    BlowTraits: How weapon and glove traits change a hero's blows and shots.

Purpose:
    This module covers the traits that decide when a weapon shines.
    Eager opens a fight, Merciless ends it, and Silent rewards an unseen kill.
    Crushing and Flurrying belong to gloves, so they work with any weapon.

Description:
    BlowTraits is a stateless rule Strategy used by the damage rules and the strikes.
    Factors multiply, like every other damage bonus of the game.
    The count of hits lives in the StatusComponent, so a rewind restores it.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.derived_stats import DerivedStats
from aog.systems.gear_traits.constants import CRUSHED, LOW_PART
from aog.systems.stats_system import StatsSystem


class BlowTraits:
    @staticmethod
    def factor(target: Entity, stats: DerivedStats) -> float:
        health, factor = target.health, 1.0
        if health.hp >= health.base_max_hp:
            factor *= 1 + stats.mods.get(mk.EAGER) / 100
        if health.hp * LOW_PART < health.base_max_hp:
            factor *= 1 + stats.mods.get(mk.MERCILESS) / 100
        return factor

    @staticmethod
    def crush(
        rules: StatsSystem,
        target: Entity,
        stats: DerivedStats,
        crit: bool,
        events: list[BaseEvent],
    ) -> None:
        """Stun with a crit, unless the last crit on this enemy did so."""
        if not crit or target.health.hp <= 0 or not stats.mods.has(mk.CRUSHING):
            return
        spent = target.status.spent
        if CRUSHED in spent:
            spent.discard(CRUSHED)
            return
        spent.add(CRUSHED)
        StunRules.stun(rules, target, 1, events)

    @staticmethod
    def vanish(player: Entity, target: Entity, stats: DerivedStats, unseen: bool) -> None:
        """Hide after killing an enemy that never noticed the hero."""
        turns = stats.mods.get(mk.SILENT)
        if turns and unseen and target.health.hp <= 0:
            player.status.buffs["hidden"] = max(turns, player.status.buffs.get("hidden", 0))

    @staticmethod
    def flurries(player: Entity, target: Entity, stats: DerivedStats) -> bool:
        """Count a melee hit; True when this one lands a second time."""
        every = stats.mods.get(mk.FLURRYING)
        if not every:
            return False
        player.status.flurry += 1
        if player.status.flurry < every:
            return False
        player.status.flurry = 0
        return target.alive and target.health.hp > 0
