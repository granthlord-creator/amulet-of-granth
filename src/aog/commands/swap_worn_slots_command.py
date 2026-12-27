"""
Classes or Structs:
    SwapWornSlotsCommand: Swaps the items in two equipment slots, a free action.

Purpose:
    This module lets the player swap hands or rings without spending time.
    Each item must fit the slot it moves into.
    Moving an item into an empty slot is also allowed.

Description:
    SwapWornSlotsCommand implements BaseCommand with takes_time set to false.
    It checks both slot names and both items' allowed slots before changing anything.
    An InventoryChangedEvent tells the inventory screen to redraw.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.content.constants import SLOTS
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.item_moved_event import ItemMovedEvent
from aog.systems.game_rules import GameRules


class SwapWornSlotsCommand(BaseCommand):
    takes_time = False

    def __init__(self, first: str, second: str) -> None:
        super().__init__()
        self.first, self.second = str(first), str(second)

    def to_record(self) -> Record:
        return ["slot_swap", self.first, self.second]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        a, b = self.first, self.second
        if a not in SLOTS or b not in SLOTS or a == b:
            return None
        equipment = world.player.equipment
        assert equipment is not None
        item_a, item_b = equipment.get(a), equipment.get(b)
        if item_a is None or b not in rules.content.item(item_a).slots:
            return None
        if item_b and a not in rules.content.item(item_b).slots:
            return None
        equipment.slots.pop(a, None)
        equipment.slots.pop(b, None)
        equipment.slots[b] = item_a
        if item_b:
            equipment.slots[a] = item_b
        events += [InventoryChangedEvent(), ItemMovedEvent(world.player.eid, item_a)]
        return 0
