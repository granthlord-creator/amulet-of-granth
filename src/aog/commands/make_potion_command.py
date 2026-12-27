"""
Classes or Structs:
    MakePotionCommand: Makes a chosen potion with Distill or Field Brew.

Purpose:
    This module turns a choice from the recipe list into one action of the hero.
    It checks the recipe again, so a saved game or a rewind can never cheat.
    The ability recharges just as if it had been used without a choice.

Description:
    MakePotionCommand extends UseAbilityCommand with the key of the wanted potion.
    Its journal record holds the ability and the potion, so replays make the same one.
    An Echo stands still for this turn, because it has no bag of its own to fill.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.use_ability_command import UseAbilityCommand
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.ability_used_event import AbilityUsedEvent
from aog.systems.abilities.base_recipe_ability import BaseRecipeAbility
from aog.systems.game_rules import GameRules


class MakePotionCommand(UseAbilityCommand):
    def __init__(self, ability_key: str, potion: str) -> None:
        super().__init__(ability_key)
        self.potion = str(potion)

    def to_record(self) -> Record:
        return ["make", self.ability_key, self.potion]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        registry, player = rules.abilities, world.player
        ability = registry.get(self.ability_key)
        if not isinstance(ability, BaseRecipeAbility):
            return None
        if registry.unavailable(world, player, ability.key) is not None:
            return None
        if self.potion not in ability.recipes(world, player):
            return None
        events.append(AbilityUsedEvent(player.eid, ability.key, None))
        registry.spend(world, player, ability)
        return ability.make(world, player, self.potion, events)
