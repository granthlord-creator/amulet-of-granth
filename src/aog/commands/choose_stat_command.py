"""
Classes or Structs:
    ChooseStatCommand: Spends one level-up point on the chosen attribute.

Purpose:
    This module turns the level-up choice into a replayable action.
    Saves store the choice like any other command, so loading a run restores the same hero.
    Choosing takes no game time, because it happens between turns.

Description:
    ChooseStatCommand implements BaseCommand with takes_time set to False.
    It asks the LevelUpSystem to spend the point, which fails when none is waiting.
    A failed choice returns None so the timeline records nothing.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.game_rules import GameRules


class ChooseStatCommand(BaseCommand):
    takes_time = False

    def __init__(self, stat_key: str) -> None:
        super().__init__()
        self.stat_key = str(stat_key)

    def to_record(self) -> Record:
        return ["stat", self.stat_key]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        if not rules.level_ups.choose(world, self.stat_key):
            return None
        events.append(InventoryChangedEvent())
        return 0
