"""
Classes or Structs:
    SortBagCommand: Puts the bag in a tidy order as a free action.

Purpose:
    This module saves the player from dragging every item by hand.
    Tidying takes no time, just like moving a single item.
    A bag that is already tidy refuses the command, so nothing useless is recorded.

Description:
    SortBagCommand implements BaseCommand with takes_time set to false.
    It asks the BagSorter for the new order and writes it into the inventory.
    An InventoryChangedEvent tells the inventory screen to redraw.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.game_rules import GameRules


class SortBagCommand(BaseCommand):
    takes_time = False

    def to_record(self) -> Record:
        return ["sort_bag"]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        inventory = world.player.inventory
        assert inventory is not None
        tidy = rules.sorter.sorted_cells(world)
        if tidy == inventory.cells:
            return None
        inventory.cells[:] = tidy
        events.append(InventoryChangedEvent())
        return 0
