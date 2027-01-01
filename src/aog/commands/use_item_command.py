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
from aog.systems.faith.constants import (
    HEALING_POTION,
    LOUD_NOISE,
    NOISE_SCROLL,
    POTION_IN_FIGHT,
    TRANSFER_READ,
    TRANSFER_SCROLL,
)
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.faith.silence_rules import SilenceRules
from aog.systems.game_rules import GameRules


class UseItemCommand(BaseCommand):
    def __init__(self, bag_index: int, *target: int) -> None:
        super().__init__()
        self.bag_index = int(bag_index)
        self.target = tuple(int(t) for t in target)

    def to_record(self) -> Record:
        return ["use", self.bag_index, *self.target]

    def deed(self, world: World, rules: GameRules) -> str:
        """A scroll or potion is only held against someone who knew what it was."""
        inventory = world.player.inventory
        if inventory is None or not inventory.is_valid(self.bag_index):
            return ""
        key = inventory.cells[self.bag_index]
        base = rules.ranged.stacks.split(key)[0] if key is not None else ""
        if not base or not world.identification.knows(base):
            return ""
        if base == TRANSFER_SCROLL:
            return TRANSFER_READ
        if base == HEALING_POTION:
            return POTION_IN_FIGHT if FoeWatch.after(world) else ""
        muted = SilenceRules.muted(world, world.player.position.point)
        return LOUD_NOISE if base == NOISE_SCROLL and not muted else ""

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        cost = rules.stats.move_time(world.player)
        if not rules.items.use(world, world.player, self.bag_index, self.target, events):
            return None
        return cost
