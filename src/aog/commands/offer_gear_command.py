"""
Classes or Structs:
    OfferGearCommand: Gives a good piece of gear from the bag to Gorrum.

Purpose:
    This module turns magic gear that nobody wants into Favour.
    Only Gorrum takes it, and only pieces that are worth his time.
    Without shops that buy, this is the one use for spare treasure.

Description:
    OfferGearCommand is a concrete Command that takes one turn.
    The piece is gone for good, unless the turn is rewound.
    The deed is judged by BaseCommand like every other one.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.faith.constants import OFFERING
from aog.systems.faith.offerings import Offerings
from aog.systems.game_rules import GameRules


class OfferGearCommand(BaseCommand):
    def __init__(self, bag_index: int) -> None:
        super().__init__()
        self.bag_index = int(bag_index)

    def to_record(self) -> Record:
        return ["offer", self.bag_index]

    def deed(self, world: World, rules: GameRules) -> str:
        return OFFERING

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        inventory = world.hero.inventory
        if inventory is None or not inventory.is_valid(self.bag_index):
            return None
        key = inventory.cells[self.bag_index]
        if key is None or not Offerings.wanted(world.hero, rules.content, key):
            return None
        inventory.cells[self.bag_index] = None
        world.log(f"You hand Gorrum the {rules.naming.name(world, key)}.")
        events += [
            InventoryChangedEvent(),
            StatusAppliedEvent(world.hero.eid, OFFERING, 0),
        ]
        return rules.stats.move_time(world.hero)
