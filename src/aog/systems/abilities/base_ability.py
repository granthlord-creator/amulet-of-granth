"""
Classes or Structs:
    BaseAbility: Abstract Strategy for one active ability with a cooldown.

Purpose:
    This module defines the shape every hotbar ability shares.
    An ability has a key, a display name, a cooldown and an activation.
    The command layer handles cooldowns so abilities only describe their effect.

Description:
    BaseAbility is the Strategy interface with an activate method.
    Activate changes the world, appends events and returns the time the ability took.
    Concrete abilities receive their collaborators through constructors.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class BaseAbility(ABC):
    key: ClassVar[str] = ""
    display_name: ClassVar[str] = ""
    cooldown: ClassVar[int] = 0
    description: ClassVar[str] = ""

    @abstractmethod
    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        """Perform the ability and return its time cost."""
