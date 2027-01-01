"""
Classes or Structs:
    LookOverCommand: Learns what everything in a shop is.

Purpose:
    This module makes a visit to a merchant identify potions and scrolls.
    Nobody should have to buy a potion without knowing it.
    The knowledge is part of the world, so it has to come from a command.

Description:
    LookOverCommand implements BaseCommand and hands the work to the TradeSystem.
    It takes no time and is invalid when the hero already knows everything on the shelf.
    The shop window sends it when it opens.
"""

from __future__ import annotations

from typing import ClassVar

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class LookOverCommand(BaseCommand):
    takes_time: ClassVar[bool] = False

    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        self.spot = (int(x), int(y))

    def to_record(self) -> Record:
        return ["look_over", *self.spot]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        return 0 if rules.trade.look_over(world, self.spot) else None
