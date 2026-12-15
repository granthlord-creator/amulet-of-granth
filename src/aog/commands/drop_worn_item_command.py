"""
Classes or Structs:
    DropWornItemCommand: Drops a worn item straight onto the floor.

Purpose:
    This module lets the player drag worn gear off the character sheet to discard it.
    Dropping worn gear takes a turn, like taking it off.
    The item lands on the nearest free floor tile.

Description:
    DropWornItemCommand implements BaseCommand and asks the LootSystem to place the item.
    If no free tile is found the command is invalid and nothing changes.
    Health is clamped afterwards in case the item raised maximum health.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.item_unequipped_event import ItemUnequippedEvent
from aog.systems.game_rules import GameRules


class DropWornItemCommand(BaseCommand):
    def __init__(self, slot: str) -> None:
        super().__init__()
        self.slot = str(slot)

    def to_record(self) -> Record:
        return ["drop_slot", self.slot]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.equipment is not None
        key = player.equipment.get(self.slot)
        if key is None:
            return None
        cost = rules.stats.move_time(player)
        if not rules.loot.drop_near(world, player.position.x, player.position.y, key):
            return None
        player.equipment.slots.pop(self.slot)
        rules.stats.clamp_hp(player)
        events.append(ItemUnequippedEvent(player.eid, key))
        world.log(f"You drop the {rules.naming.name(world, key)}.")
        return cost
