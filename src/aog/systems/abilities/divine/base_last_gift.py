"""
Classes or Structs:
    BaseLastGift: The common part of every last gift that the hero starts by hand.

Purpose:
    This module holds what Dawn, the First Spell and the Day That Was have in common.
    Each of them works once per floor and takes one turn.
    A new gift only says what it does.

Description:
    BaseLastGift is a Template Method on top of BaseAbility.
    A used gift is marked in the counters of the floor, which are rewound with the world.
    Concrete gifts implement _give and may add their own reasons to refuse.
"""

from __future__ import annotations

from abc import abstractmethod

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.stats_system import StatsSystem


class BaseLastGift(BaseAbility):
    once_per_floor = True

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        return "Already used on this floor" if world.floor_counters.get(self.key) else None

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        world.floor_counters[self.key] = 1
        self._give(world, player, events)
        return self._stats.move_time(player)

    @abstractmethod
    def _give(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        """What the god does."""
