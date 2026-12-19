"""
Classes or Structs:
    DebugGiveItemCommand: Puts any item into the player's bag by its key.

Purpose:
    This module is the armory's way of handing out weapons, ammunition, armour and tomes.
    Items are given by base key, so ammunition arrives as a full stack.
    A full bag refuses the item instead of dropping it, so nothing is lost silently.

Description:
    DebugGiveItemCommand is a BaseDebugCommand recorded as debug_give with an item key.
    The key must name a template in the content registry, ignoring any enchantment suffix.
    An InventoryChangedEvent lets the bag view and the hotbar refresh.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.game_rules import GameRules


class DebugGiveItemCommand(BaseDebugCommand):
    def __init__(self, key: str) -> None:
        super().__init__()
        self.key = str(key)

    def to_record(self) -> Record:
        return ["debug_give", self.key]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        inventory = world.player.inventory
        if ItemKey.base_of(self.key) not in rules.content.items or inventory is None:
            return False
        index = inventory.first_free()
        if index < 0:
            return False
        inventory.cells[index] = self.key
        events.append(InventoryChangedEvent())
        world.log(f"[debug] Received {rules.naming.name(world, self.key)}.")
        return True
