"""
Classes or Structs:
    ElementControl: Freezes, roots and slows enemies for the Elementalist.

Purpose:
    This module keeps an Elementalist from locking an enemy down forever.
    After a freeze or a root an enemy shrugs both off for some turns.
    Bosses are never stopped at all, they are only slowed.

Description:
    An enemy that can't be stopped is slowed for a short time instead, so no hit is wasted.
    The SETTLED buff counts the turns until the enemy can be stopped again.
    The conditions themselves are applied by AfflictionSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.elements.constants import SETTLED, SETTLED_TURNS, SLOWED_TURNS


class ElementControl:
    def __init__(self, afflictions: AfflictionSystem) -> None:
        self._afflictions = afflictions

    @staticmethod
    def stoppable(target: Entity) -> bool:
        boss = target.monster is not None and target.monster.boss
        return not boss and SETTLED not in target.status.buffs

    def stop(self, target: Entity, key: str, turns: int, events: list[BaseEvent]) -> None:
        """Freeze or root an enemy, or slow it when it can't be stopped now."""
        if not self.stoppable(target):
            self.slow(target, SLOWED_TURNS, events)
            return
        self._afflictions.apply_condition(target, key, turns, events)
        target.status.buffs[SETTLED] = turns + SETTLED_TURNS

    def slow(self, target: Entity, turns: int, events: list[BaseEvent]) -> None:
        self._afflictions.apply_condition(target, "slowed", turns, events)
