"""
Classes or Structs:
    UseItemCommand: Reads a scroll or drinks a potion, with an optional target.

Purpose:
    This module turns using a consumable into a replayable action.
    Identify takes a bag index and Blink takes a tile, while other items need no target.
    Using an item takes a turn.

Description:
    UseItemCommand implements BaseCommand and delegates to the ItemUseSystem.
    The target is stored as a tuple of integers so it saves cleanly to JSON.
    The time cost is read before the effect, since a potion of Haste must not speed up its own
    drinking.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class UseItemCommand(BaseCommand):
    def __init__(self, bag_index: int, *target: int) -> None:
        super().__init__()
        self.bag_index = int(bag_index)
        self.target = tuple(int(t) for t in target)

    def to_record(self) -> Record:
        return ["use", self.bag_index, *self.target]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        cost = rules.stats.move_time(world.player)
        if not rules.items.use(world, world.player, self.bag_index, self.target, events):
            return None
        return cost
