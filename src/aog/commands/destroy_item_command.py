"""
Classes or Structs:
    DestroyItemCommand: Free action that removes one bag cell for good.

Purpose:
    This module lets the player get rid of an item without leaving it on the floor.
    The whole stack goes at once, because nobody wants to break nine scrolls one by one.
    Worn gear has to be taken off first, so a slip can't cost a weapon in the hand.

Description:
    DestroyItemCommand is a concrete Command that takes no time, like dropping from the bag.
    Rewinding time brings the item back like any other change.
    The bag screen asks before it sends this command for valuable gear.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.item_destroyed_event import ItemDestroyedEvent
from aog.systems.game_rules import GameRules


class DestroyItemCommand(BaseCommand):
    takes_time = False

    def __init__(self, bag_index: int) -> None:
        super().__init__()
        self.bag_index = int(bag_index)

    def to_record(self) -> Record:
        return ["destroy_inv", self.bag_index]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        inventory = player.inventory
        assert inventory is not None
        if not inventory.is_valid(self.bag_index):
            return None
        key = inventory.cells[self.bag_index]
        if key is None or rules.content.item(key).relic:
            return None
        world.log(f"You destroy the {rules.naming.name(world, key)}.")
        inventory.cells[self.bag_index] = None
        events += [InventoryChangedEvent(), ItemDestroyedEvent(player.eid, key)]
        return 0
