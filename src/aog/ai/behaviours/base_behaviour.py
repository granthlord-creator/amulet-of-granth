"""
Classes or Structs:
    BaseBehaviour: Abstract Strategy for one habit of a monster.

Purpose:
    This module defines what every monster behaviour looks like to the brain.
    A behaviour may take over the monster's action or pass it on.
    That lets one monster combine habits without special cases.

Description:
    BaseBehaviour is a link in a Chain of Responsibility with a single try_act method.
    It returns True when the action was used and False to let the next link decide.
    Implementations keep no state of their own and use the monster's BrainComponent.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class BaseBehaviour(ABC):
    @abstractmethod
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """Use this monster's action; False leaves it to the next behaviour."""
