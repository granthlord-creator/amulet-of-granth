"""
Classes or Structs:
    EquipCommand: Wears an item from the bag in a chosen slot.

Purpose:
    This module puts gear on, which takes a turn.
    Whatever was in the slot goes back into the bag cell the new item came from.
    The item must fit the slot and be allowed for the race and class, or the command is invalid.

Description:
    EquipCommand implements BaseCommand and delegates the swap to the EquipmentSystem.
    The EquipmentSystem refuses when a two-handed swap would not fit in the bag.
    An ItemEquippedEvent and a log line report the item by its run-specific name.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.item_equipped_event import ItemEquippedEvent
from aog.systems.game_rules import GameRules
from aog.systems.gear_traits.pace_traits import PaceTraits


class EquipCommand(BaseCommand):
    def __init__(self, bag_index: int, slot: str) -> None:
        super().__init__()
        self.bag_index, self.slot = int(bag_index), str(slot)

    def to_record(self) -> Record:
        return ["equip", self.bag_index, self.slot]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.inventory is not None
        inventory = player.inventory
        if not inventory.is_valid(self.bag_index):
            return None
        key = inventory.cells[self.bag_index]
        if key is None or self.slot not in rules.content.item(key).slots:
            return None
        if rules.gear_rules.forbidden(player, key) is not None:
            return None
        usual, mods = rules.stats.move_time(player), rules.modifiers.of(player)
        cost = PaceTraits.swap_time(mods, self.slot, usual)
        if not rules.equipment.equip(player, self.bag_index, self.slot):
            return None
        rules.gear_rules.oath.check_gear(world, player)
        events.append(ItemEquippedEvent(player.eid, key))
        world.log(f"You equip the {rules.naming.name(world, key)}.")
        return cost
