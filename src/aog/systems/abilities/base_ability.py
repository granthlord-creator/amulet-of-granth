"""
Classes or Structs:
    BaseAbility: Abstract Strategy for one active class or racial ability.

Purpose:
    This module defines the shape every hotbar ability shares.
    An ability has a key, a name, a cooldown or per-floor uses, a blood cost and an effect.
    The command layer handles the shared costs so abilities only describe their effect.

Description:
    BaseAbility is the Strategy interface with unavailable and activate methods.
    Unavailable names why the ability cannot be used now, without changing anything.
    Activate changes the world, appends events and returns the time the ability took.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.core.base_event import BaseEvent
from aog.core.types import Color
from aog.ecs.entity import Entity
from aog.ecs.world import World

DEFAULT_ICON_COLOR: Color = (200, 190, 220)


class BaseAbility(ABC):
    key: str = ""
    display_name: str = ""
    cooldown: int = 0
    description: str = ""
    per_floor: int = 0
    hp_cost_pct: int = 0
    glyph: str = ""
    icon_color: Color = DEFAULT_ICON_COLOR

    def unavailable(self, world: World, player: Entity) -> str | None:
        """A short reason the ability cannot be used right now, or None when it can."""
        return None

    @abstractmethod
    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        """Perform the ability and return its time cost; only called when it is available."""

    def finish(self, world: World, player: Entity) -> None:
        """Clean up once the ability's own time has passed; most abilities need nothing."""
