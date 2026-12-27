"""
Classes or Structs:
    ChooseItemCommand: Command that takes one of the items a scroll has offered.

Purpose:
    This module hands over the item picked from a Scroll of Acquirement.
    The two others vanish, so the choice is final unless the hero rewinds.
    A full bag never costs the item, because it lands on the floor instead.

Description:
    ChooseItemCommand implements BaseCommand and records the number of the card.
    Choosing takes no game time, just like picking a perk.
    ItemStacks and LootSystem decide where the item ends up.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.systems.game_rules import GameRules

FLOOR_REACH = 8


class ChooseItemCommand(BaseCommand):
    takes_time = False

    def __init__(self, index: int) -> None:
        super().__init__()
        self.index = int(index)

    def to_record(self) -> Record:
        return ["take", self.index]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.inventory is not None
        if not world.item_offers or not 0 <= self.index < len(world.item_offers[0]):
            return None
        key = world.item_offers.pop(0)[self.index]
        name = rules.naming.name(world, key)
        if rules.ranged.stacks.stow(player.inventory.cells, key) is None:
            events += [InventoryChangedEvent(), ItemPickedUpEvent(player.eid, key)]
            world.log(f"You take the {name}.")
        else:
            rules.loot.drop_near(world, *player.position.point, key, FLOOR_REACH)
            world.log(f"Your bag is full. The {name} lands at your feet.")
        return 0
