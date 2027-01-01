"""
Classes or Structs:
    BuyCommand: Buys one piece from the merchant beside the hero.

Purpose:
    This module turns a purchase into a replayable action.
    Buying takes no time, and a rewind undoes it together with the turn before it.
    Only a Time Sand is final.

Description:
    BuyCommand implements BaseCommand and hands the work to the TradeSystem.
    The merchant's tile and the place on the shelf are part of the record.
    The Timeline asks wants_sand first, because it alone knows how many Sands the hero has.
"""

from __future__ import annotations

from typing import ClassVar

from aog.commands.base_command import BaseCommand, Record
from aog.content.shop_book import TIME_SAND
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class BuyCommand(BaseCommand):
    takes_time: ClassVar[bool] = False

    def __init__(self, x: int, y: int, index: int) -> None:
        super().__init__()
        self.spot, self.index = (int(x), int(y)), int(index)

    def to_record(self) -> Record:
        return ["buy", *self.spot, self.index]

    def wants_sand(self, world: World) -> bool:
        shop = world.shops.get(self.spot)
        return shop is not None and shop.good(self.index) == TIME_SAND

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        return 0 if rules.trade.sell(world, self.spot, self.index, events) else None
