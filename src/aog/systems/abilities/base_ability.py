"""
Classes or Structs:
    BaseAbility: Abstract special skill with a cooldown, a price and an effect.

Purpose:
    This module defines the interface shared by every class ability.
    It keeps the rules for when an ability can be used next to the ability itself.
    New abilities only need a new subclass and a line in the registry.

Description:
    BaseAbility is the Strategy interface that UseAbilityCommand calls through the registry.
    Class attributes describe the button, and the optional methods adapt it to the hero.
    Blood prices and recharging are charged by the AbilityRegistry, never by the ability.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.core.base_event import BaseEvent
from aog.core.types import Color, Point
from aog.ecs.entity import Entity
from aog.ecs.world import World

DEFAULT_ICON_COLOR: Color = (200, 190, 220)


class BaseAbility(ABC):
    key: str = ""
    display_name: str = ""
    summary: str = ""
    cooldown: int = 0
    description: str = ""
    hp_cost_pct: int = 0
    once_per_floor: bool = False
    targeted: bool = False
    magic: bool = False
    glyph: str = ""
    icon_color: Color = DEFAULT_ICON_COLOR

    def variant(self, player: Entity) -> str:
        """The key of the ability that takes this one's button with the gear in hand."""
        return self.key

    def charges(self, player: Entity) -> int | None:
        """A small count for the button, or None when the ability has nothing to count."""
        return None

    def element(self, player: Entity) -> str:
        """The element the ability would use now, or an empty text when it has none."""
        return ""

    def note(self, player: Entity) -> str:
        """An extra line for the explanation, about the hero's situation right now."""
        return ""

    def unavailable(self, world: World, player: Entity) -> str | None:
        """A short reason the ability cannot be used right now, or None when it can."""
        return None

    @abstractmethod
    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        """Perform the ability and return its time cost; only called when it is available."""
