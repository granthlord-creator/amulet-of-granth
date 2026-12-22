"""
Classes or Structs:
    TomeEffect: Spell tome that teaches one spell when read.

Purpose:
    This module is how spells are learned from loot.
    A tome that cannot be learned yet, such as a duo tome without both schools, is not used up.
    Learning may also let the reader comprehend a duo spell of two mastered schools.

Description:
    TomeEffect implements the BaseItemEffect Strategy, one instance per tome bound to its spell.
    Its target check asks SpellLearning for a problem and logs it, which refuses the whole action.
    Applying it hands the spell key to SpellLearning.learn, which also unlocks duo spells.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.spells.spell_learning import SpellLearning


class TomeEffect(BaseItemEffect):
    def __init__(self, learning: SpellLearning, spell_key: str) -> None:
        self._learning = learning
        self.spell_key = spell_key

    def is_valid_target(
        self, world: World, player: Entity, bag_index: int, target: tuple[int, ...]
    ) -> bool:
        problem = self._learning.problem(player, self.spell_key)
        if problem is not None:
            world.log(problem)
            return False
        return True

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        self._learning.learn(world, player, self.spell_key)
