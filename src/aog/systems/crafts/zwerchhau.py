"""
Classes or Structs:
    Zwerchhau: Hits back every enemy that strikes a braced Warrior.

Purpose:
    This module turns Brace into a threat for whoever attacks the Warrior.
    A blow that lands or is blocked is answered at once with a normal hit.
    Each enemy is answered once per turn, and arrows and spells never are.

Description:
    Zwerchhau is asked by the CombatSystem after each melee blow against the hero.
    It works in the first four of the five turns of Brace, for both kinds of guard.
    The CraftComponent remembers who was already answered during this turn.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.crafts.constants import COUNTER_LEFT, ZWERCHHAU
from aog.systems.stats_system import StatsSystem

GUARDS = ("brace", "brace_firm")
Strike = Callable[[World, Entity, Entity, list[BaseEvent]], None]


class Zwerchhau:
    def __init__(self, stats: StatsSystem, strike: Strike) -> None:
        self._stats = stats
        self._strike = strike

    def answer(
        self, world: World, monster: Entity, player: Entity, events: list[BaseEvent]
    ) -> bool:
        """Hit the attacker back; False when nothing happened."""
        if not monster.alive or player.health.hp <= 0 or not self._ready(world, player):
            return False
        craft = player.craft
        if craft is None or monster.eid in craft.countered:
            return False
        if monster.position.distance_to(player.position) > 1:
            return False
        craft.countered.append(monster.eid)
        events.append(StatusAppliedEvent(player.eid, ZWERCHHAU, 0))
        world.log("Zwerchhau! You strike back.")
        self._strike(world, player, monster, events)
        return True

    def _ready(self, world: World, player: Entity) -> bool:
        left = max(player.status.buffs.get(guard, 0) for guard in GUARDS)
        if left < COUNTER_LEFT or not self._stats.modifiers.of(player).has(mk.ZWERCHHAU):
            return False
        craft = player.craft
        if craft is not None and craft.counter_tick != world.ticks:
            craft.counter_tick = world.ticks
            craft.countered.clear()
        return True
