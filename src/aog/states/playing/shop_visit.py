"""
Classes or Structs:
    ShopVisit: Walks the hero to a merchant and trades there.

Purpose:
    This module turns a click on a merchant into a visit.
    The hero walks over by themselves, and the window opens as soon as they arrive.
    It also knows the one reason for a refusal that the world can't know: a full set of Sands.

Description:
    ShopVisit holds the open window's merchant and sends BuyCommand and LookOverCommand.
    The update method runs every frame and opens the window once the walk is over.
    It runs on the main thread like the rest of the controller.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.commands.buy_command import BuyCommand
from aog.commands.look_over_command import LookOverCommand
from aog.content.shop_book import TIME_SAND
from aog.core.types import Point
from aog.factories.shop_placer import ShopPlacer
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.travel_planner import TravelPlanner


class ShopVisit:
    def __init__(
        self, session: GameSession, autopilot: AutoPilot, travel: TravelPlanner
    ) -> None:
        self._session = session
        self._autopilot = autopilot
        self._travel = travel
        self.spot: Point | None = None
        self._goal: Point | None = None
        self.listeners: list[Callable[[], None]] = []

    def open_here(self) -> bool:
        """Open the window of the merchant beside the hero; False when there is none."""
        session = self._session
        spot = session.rules.trade.merchant_near(session.world)
        if spot is None or not session.world.player.alive:
            return False
        self._autopilot.reset()
        self._goal, self.spot = None, spot
        if session.rules.trade.unknown(session.world, spot):
            session.act(LookOverCommand(*spot))
        for listener in self.listeners:
            listener()
        return True

    def close(self) -> None:
        self.spot = self._goal = None

    def call_on(self, spot: Point) -> bool:
        """Go to a merchant that was clicked; False when no known way leads there."""
        if self._session.rules.trade.merchant_near(self._session.world) == spot:
            return self.open_here()
        path = self._travel.path_to(ShopPlacer.front(spot))
        if not path:
            return False
        self._autopilot.exploring = False
        self._autopilot.walk(path)
        self._goal = spot
        return True

    def give_up(self) -> None:
        """The player wants something else, so arriving opens nothing."""
        self._goal = None

    def update(self) -> None:
        if self._goal is None or self._autopilot.path:
            return
        session = self._session
        arrived = session.rules.trade.merchant_near(session.world) == self._goal
        self._goal = None
        if arrived:
            self.open_here()

    def refusal(self, index: int) -> str | None:
        session = self._session
        if self.spot is None or self.spot not in session.world.shops:
            return "No merchant here"
        reason = session.rules.trade.refusal(session.world, self.spot, index)
        timeline = session.timeline
        if reason is None and self.is_final(index) and timeline.owned_sand >= timeline.max_sand:
            return "You can't hold another Time Sand"
        return reason

    def is_final(self, index: int) -> bool:
        """Whether no rewind would go past this purchase."""
        shop = self._session.world.shops.get(self.spot) if self.spot is not None else None
        return shop is not None and shop.good(index) == TIME_SAND

    def buy(self, index: int) -> bool:
        if self.spot is None or self.refusal(index) is not None:
            return False
        return self._session.act(BuyCommand(*self.spot, index))
