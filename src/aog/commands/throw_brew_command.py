"""
Classes or Structs:
    ThrowBrewCommand: Pours a potion from the bag into a bomb and throws it at once.

Purpose:
    This module turns choosing a potion and throwing the bomb into one action.
    Nobody has to spend a turn on pouring first, which made mixed bombs too slow for a fight.
    The potion is only used up when the bomb really flies.

Description:
    ThrowBrewCommand extends UseAbilityCommand and pours the potion through BrewRules first.
    Every check runs before anything changes, so a refused throw leaves the bag untouched.
    Its record holds the bag cell and the tile, so a saved run replays the same mix.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.use_ability_command import UseAbilityCommand
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.item_used_event import ItemUsedEvent
from aog.systems.crafts.brew_rules import BOMB_KEY
from aog.systems.game_rules import GameRules


class ThrowBrewCommand(UseAbilityCommand):
    def __init__(self, bag_index: int, x: int, y: int) -> None:
        super().__init__(BOMB_KEY, x, y)
        self.bag_index = int(bag_index)

    def to_record(self) -> Record:
        return ["throw_brew", self.bag_index, *(self.tile or ())]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.inventory is not None
        if not player.inventory.is_valid(self.bag_index):
            return None
        key = player.inventory.cells[self.bag_index]
        if key is None or not rules.brews.can_pour(player, key):
            return None
        if rules.abilities.unavailable(world, player, self.ability_key, self.tile) is not None:
            return None
        key, player.inventory.cells[self.bag_index] = rules.ranged.stacks.split(key)
        rules.brews.pour(player, key)
        events.append(ItemUsedEvent(player.eid, key))
        return super()._apply(world, rules, events)
