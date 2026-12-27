"""
Classes or Structs:
    BaseRecipeAbility: Abstract ability that makes one potion out of several possible ones.

Purpose:
    This module gives Distill and Field Brew the same way to offer a choice.
    The interface shows a small list when there is more than one recipe.
    With a single recipe the ability works at once, as every other one does.

Description:
    Subclasses list their recipes and make one of them, and the first is the usual one.
    MakePotionCommand makes a chosen recipe, and UseAbilityCommand makes the first.
    The recipes only read the world, so showing them never changes the game.
"""

from __future__ import annotations

from abc import abstractmethod

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility


class BaseRecipeAbility(BaseAbility):
    @abstractmethod
    def recipes(self, world: World, player: Entity) -> tuple[str, ...]:
        """The potions that can be made right now."""

    @abstractmethod
    def make(self, world: World, player: Entity, result: str, events: list[BaseEvent]) -> int:
        """Make one of the recipes and return its time cost."""

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        return self.make(world, player, self.recipes(world, player)[0], events)
