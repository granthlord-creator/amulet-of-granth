"""
Classes or Structs:
    BaseMonsterAi: Abstract Strategy that decides and performs one monster action.

Purpose:
    This module defines how the time system asks a monster to act.
    Different monsters could behave differently by swapping in another Strategy.
    The time system only knows this interface, not any particular behaviour.

Description:
    BaseMonsterAi is the Strategy interface with a single act method.
    Act receives the world, the monster with enough banked energy and the event list.
    Implementations may move the monster, attack or decide to give up the chase.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class BaseMonsterAi(ABC):
    @abstractmethod
    def act(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        """Spend one action for this monster."""
