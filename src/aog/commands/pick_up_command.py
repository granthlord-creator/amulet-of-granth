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
    An ItemPickedUpEvent reports it, and keen races may recognise a scroll or potion at once.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.content import modifier_keys as mk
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
        self._recognise(world, rules, key)
        return rules.stats.move_time(player)

    @staticmethod
    def _recognise(world: World, rules: GameRules, key: str) -> None:
        """Keen races sometimes know a scroll or potion the moment they pick it up."""
        if not rules.content.item(key).consumable or world.identification.knows(key):
            return
        chance = rules.stats.modifiers.of(world.player).get(mk.ID_ON_PICKUP)
        if chance > 0 and world.rng.random() * 100 < chance:
            world.identification.learn(key)
            world.log(f"You recognise it: {rules.content.item(key).name}!")
