"""
Classes or Structs:
    MoveInBagCommand: Swaps two bag cells, a free action.

Purpose:
    This module lets the player sort the bag without spending time.
    Sorting is recorded so replays reproduce the bag layout exactly.
    It never creates a rewind snapshot, so a rewind always steps back a whole turn.

Description:
    MoveInBagCommand implements BaseCommand with takes_time set to false.
    The source cell must hold an item, and the destination may be empty or occupied.
    An InventoryChangedEvent tells the inventory screen to redraw.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.game_rules import GameRules


class MoveInBagCommand(BaseCommand):
    takes_time = False

    def __init__(self, source: int, destination: int) -> None:
        super().__init__()
        self.source, self.destination = int(source), int(destination)

    def to_record(self) -> Record:
        return ["inv_move", self.source, self.destination]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        inventory = world.player.inventory
        assert inventory is not None
        a, b = self.source, self.destination
        if (
            not (inventory.is_valid(a) and inventory.is_valid(b))
            or a == b
            or inventory.cells[a] is None
        ):
            return None
        cells = inventory.cells
        cells[a], cells[b] = cells[b], cells[a]
        events.append(InventoryChangedEvent())
        return 0
