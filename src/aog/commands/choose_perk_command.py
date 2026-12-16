"""
Classes or Structs:
    ChoosePerkCommand: Picks one perk from the oldest pending perk offer.

Purpose:
    This module turns a click on a perk card into a replayable action.
    Saves store the choice like any other command, so loading a run restores the same perks.
    Choosing takes no game time, because it happens between turns.

Description:
    ChoosePerkCommand implements BaseCommand with takes_time set to False.
    It asks the PerkSystem to apply the perk, which fails if the key was not on offer.
    A failed choice returns None so the timeline records nothing.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.game_rules import GameRules


class ChoosePerkCommand(BaseCommand):
    takes_time = False

    def __init__(self, perk_key: str) -> None:
        super().__init__()
        self.perk_key = str(perk_key)

    def to_record(self) -> Record:
        return ["perk", self.perk_key]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        if not rules.perks.choose(world, self.perk_key):
            return None
        events.append(InventoryChangedEvent())
        return 0
