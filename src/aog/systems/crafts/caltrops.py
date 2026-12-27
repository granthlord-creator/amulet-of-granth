"""
Classes or Structs:
    Caltrops: Hurts every enemy that steps onto scattered spikes.

Purpose:
    This module makes the Rogue's spikes punish movement instead of standing still.
    Each step onto a spiked tile hurts once and drives Poisoned Blade's poison one bite deeper.
    The hero knows where the spikes lie and walks over them unharmed.

Description:
    The spikes are a ground zone whose power was fixed when they were thrown.
    TimeSystem calls the crossed method after every action in which an enemy may have moved.
    Extra bites are only counted here and dealt by AfflictionSystem at the end of the turn.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.systems.crafts.constants import BLADE_POISON, CALTROPS
from aog.systems.death_system import DeathSystem
from aog.systems.defense_rules import DefenseRules
from aog.systems.stats_system import StatsSystem


class Caltrops:
    def __init__(self, stats: StatsSystem, death: DeathSystem) -> None:
        self._stats = stats
        self._death = death

    def crossed(
        self, world: World, monster: Entity, start: Point, events: list[BaseEvent]
    ) -> None:
        """Settle one action of an enemy that began it on the start tile."""
        here = monster.position.point
        if here == start or not monster.alive:
            return
        spikes = [z for z in world.zones if z.effect_key == CALTROPS and z.covers(here)]
        if not spikes:
            return
        damage = DefenseRules.hit(max(z.power for z in spikes), self._stats.defense(monster))
        if monster.health.gate:
            damage = min(damage, monster.health.hp - monster.health.gate)
        monster.health.hp -= damage
        if BLADE_POISON in monster.status.dots:
            monster.status.spiked += 1
        events.append(DamageTickedEvent(monster.eid, damage, CALTROPS))
        if monster.health.hp <= 0:
            self._death.kill(world, monster, events)
