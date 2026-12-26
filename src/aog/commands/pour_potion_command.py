"""
Classes or Structs:
    PourPotionCommand: Loads the Alchemist's next bombs with a potion from the bag.

Purpose:
    This command lets a potion be thrown instead of drunk.
    It takes a turn and uses the potion up, like drinking would.
    Being a command, it can be saved, rewound and replayed like any other action.

Description:
    PourPotionCommand implements the Command pattern on top of BaseCommand.
    BrewRules says which potions can be poured and remembers the choice.
    The potion becomes known, because only an Alchemist can pour and knows them all anyway.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.item_used_event import ItemUsedEvent
from aog.systems.crafts.constants import BREW_BOMBS
from aog.systems.game_rules import GameRules


class PourPotionCommand(BaseCommand):
    def __init__(self, bag_index: int) -> None:
        super().__init__()
        self.bag_index = int(bag_index)

    def to_record(self) -> Record:
        return ["pour", self.bag_index]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.inventory is not None
        if not player.inventory.is_valid(self.bag_index):
            return None
        key = player.inventory.cells[self.bag_index]
        if key is None or not rules.brews.can_pour(player, key):
            return None
        key, player.inventory.cells[self.bag_index] = rules.ranged.stacks.split(key)
        rules.brews.pour(player, key)
        events.append(ItemUsedEvent(player.eid, key))
        name = rules.content.item(key).name
        world.log(f"You pour the {name} into your next {BREW_BOMBS} bombs.")
        return rules.stats.move_time(player)
