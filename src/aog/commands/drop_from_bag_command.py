"""
Classes or Structs:
    DropFromBagCommand: Drops an item from the bag onto the floor, a free action.

Purpose:
    This module lets the player discard bag items without spending time.
    The item lands on the nearest free floor tile.
    If no tile is free the command is invalid and the item stays in the bag.

Description:
    DropFromBagCommand implements BaseCommand with takes_time set to false.
    It asks the LootSystem to place the item before clearing the bag cell.
    An InventoryChangedEvent tells the inventory screen to redraw.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.item_dropped_event import ItemDroppedEvent
from aog.systems.game_rules import GameRules


class DropFromBagCommand(BaseCommand):
    takes_time = False

    def __init__(self, bag_index: int) -> None:
        super().__init__()
        self.bag_index = int(bag_index)

    def to_record(self) -> Record:
        return ["drop_inv", self.bag_index]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        inventory = player.inventory
        assert inventory is not None
        if not inventory.is_valid(self.bag_index):
            return None
        held = inventory.cells[self.bag_index]
        if held is None:
            return None
        key, rest = rules.ranged.stacks.split(held)
        if not rules.loot.leave(world, player.position.point, key):
            return None
        world.log(f"You drop the {rules.naming.name(world, key)}.")
        inventory.cells[self.bag_index] = rest
        events += [InventoryChangedEvent(), ItemDroppedEvent(player.eid, key)]
        return 0
