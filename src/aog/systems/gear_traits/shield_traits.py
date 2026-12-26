"""
Classes or Structs:
    ShieldTraits: What a worn shield does each time it blocks.

Purpose:
    This module turns a block into more than a missed hit.
    Answering stuns the attacker, Rallying heals the hero, and Mirrored returns arrows.
    Block chance itself stays with the ordinary stats.

Description:
    ShieldTraits is a small rule Service that CombatSystem owns and hands to SpellHarm.
    Healing and returned arrows go through CombatSystem and FlowingWater, like all others.
    Heroes without the traits pass straight through.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.derived_stats import DerivedStats
from aog.systems.stats_system import StatsSystem

if TYPE_CHECKING:
    from aog.systems.combat_system import CombatSystem


class ShieldTraits:
    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def block_blow(
        self, monster: Entity, player: Entity, stats: DerivedStats, events: list[BaseEvent]
    ) -> None:
        self._rally(player, stats, events)
        if stats.mods.has(mk.ANSWERING):
            StunRules.stun(self._stats, monster, 1, events)

    def block_arrow(
        self, world: World, archer: Entity, player: Entity, power: int, events: list[BaseEvent]
    ) -> None:
        stats = self._stats.derive(player)
        self._rally(player, stats, events)
        if stats.mods.has(mk.MIRRORED) and archer.alive:
            dealt = self._combat.flow.hurt(world, player, archer, power, events)
            world.log(f"The arrow flies back at the {archer.name} for {dealt}!", heard=True)

    def _rally(self, player: Entity, stats: DerivedStats, events: list[BaseEvent]) -> None:
        share = stats.mods.get(mk.RALLYING)
        if share:
            self._combat.heal(player, max(1, stats.max_hp * share // 100), events)
