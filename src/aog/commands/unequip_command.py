"""
Classes or Structs:
    UnequipCommand: Takes a worn item off into a bag cell.

Purpose:
    This module removes gear, which takes a turn.
    The item goes into a chosen empty cell or, with index minus one, the first free cell.
    A full bag or an empty slot makes the command invalid.

Description:
    UnequipCommand implements BaseCommand and moves the key from the EquipmentComponent to the
    InventoryComponent.
    Health is clamped afterwards in case the item raised maximum health.
    An ItemUnequippedEvent and a log line report the change.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.item_unequipped_event import ItemUnequippedEvent
from aog.systems.game_rules import GameRules
from aog.systems.gear_traits.pace_traits import PaceTraits

FIRST_FREE = -1


class UnequipCommand(BaseCommand):
    def __init__(self, slot: str, bag_index: int = FIRST_FREE) -> None:
        super().__init__()
        self.slot, self.bag_index = str(slot), int(bag_index)

    def to_record(self) -> Record:
        return ["unequip", self.slot, self.bag_index]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.inventory is not None and player.equipment is not None
        inventory = player.inventory
        if self.slot not in player.equipment:
            return None
        index = inventory.first_free() if self.bag_index < 0 else self.bag_index
        if not inventory.is_valid(index) or inventory.cells[index] is not None:
            return None
        usual, mods = rules.stats.move_time(player), rules.modifiers.of(player)
        cost = PaceTraits.swap_time(mods, self.slot, usual)
        key = player.equipment.slots.pop(self.slot)
        inventory.cells[index] = key
        rules.stats.clamp_hp(player)
        events.append(ItemUnequippedEvent(player.eid, key))
        world.log(f"You take off the {rules.naming.name(world, key)}.")
        return cost
