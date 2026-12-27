"""
Classes or Structs:
    BaseItemEffect: Abstract Strategy for the effect of one scroll or potion kind.

Purpose:
    This module defines how a consumable's effect plugs into item use.
    Some effects need a target, such as a bag item to identify or a tile to blink to.
    A bad target must be refused before the item is used up.

Description:
    BaseItemEffect is the Strategy interface with is_valid_target and apply methods.
    The default target check accepts anything, and targeted effects override it.
    Apply changes the world and appends events, and it may log messages through the world.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class BaseItemEffect(ABC):
    def is_valid_target(
        self, world: World, player: Entity, bag_index: int, target: tuple[int, ...]
    ) -> bool:
        """Checked before the item is consumed; a False refuses the whole action."""
        return True

    def choices(
        self, world: World, player: Entity, bag_index: int, chosen: tuple[int, ...]
    ) -> tuple[int, ...]:
        """The items to choose from next, as numbers of ItemCells; empty when none is needed."""
        return ()

    def waste(self, player: Entity) -> str | None:
        """Why a known item would do nothing now, so it isn't used up for nothing."""
        return None

    @abstractmethod
    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        """Do what the item does. The item is already gone from the bag."""
