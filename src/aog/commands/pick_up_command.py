"""
Classes or Structs:
    PickUpCommand: Puts the item under the player into the first free bag cell.

Purpose:
    This module moves loot from the floor into the bag.
    Picking up takes a turn, so grabbing items in a fight has a cost.
    A full bag or an empty tile makes the command invalid.

Description:
    PickUpCommand implements BaseCommand using the InventoryComponent's first free cell.
    The item is removed from the world's floor item dictionary.
    An ItemPickedUpEvent and a log line report the item by its run-specific name.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.systems.game_rules import GameRules


class PickUpCommand(BaseCommand):
    def to_record(self) -> Record:
        return ["pickup"]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.inventory is not None
        point = player.position.point
        key = world.floor_items.get(point)
        index = player.inventory.first_free()
        if key is None or index < 0:
            return None
        player.inventory.cells[index] = key
        del world.floor_items[point]
        events.append(ItemPickedUpEvent(player.eid, key))
        world.log(f"You pick up the {rules.naming.name(world, key)}.")
        return rules.stats.move_time(player)
