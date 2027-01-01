"""
Classes or Structs:
    TradeSystem: Sells the goods of a merchant to the hero.

Purpose:
    This module holds the rules of buying, which takes no time.
    A refusal always comes with its reason, so the window can show it before the player tries.
    Nobody trades while an enemy is after the hero.

Description:
    TradeSystem reads and changes only the world, and two commands call it.
    Seeing a potion or scroll in a shop also identifies it.
    A Time Sand is announced with an event, because the timeline owns the Sands.
"""

from __future__ import annotations

from aog.content.shop_book import TIME_SAND
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.shop import SOLD, Shop
from aog.ecs.world import World
from aog.events.gold_changed_event import GoldChangedEvent
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.item_bought_event import ItemBoughtEvent
from aog.events.time_sand_bought_event import TimeSandBoughtEvent
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.item_stacks import ItemStacks
from aog.systems.trade.item_appraiser import ItemAppraiser


class TradeSystem:
    def __init__(
        self, appraiser: ItemAppraiser, naming: ItemNamingSystem, stacks: ItemStacks
    ) -> None:
        self.appraiser = appraiser
        self._naming = naming
        self._stacks = stacks

    @staticmethod
    def merchant_near(world: World) -> Point | None:
        """Where the merchant stands that the hero can talk to from here."""
        x, y = world.hero.position.point
        return next(
            (s for s in world.shops if max(abs(s[0] - x), abs(s[1] - y)) <= 1),
            None,
        )

    def unknown(self, world: World, spot: Point) -> list[str]:
        """The goods that the hero would recognise by looking at this shop."""
        shop = world.shops.get(spot)
        goods = shop.goods if shop is not None else ()
        return [
            key
            for key in goods
            if key not in (SOLD, TIME_SAND) and not self._naming.is_known(world, key)
        ]

    def look_over(self, world: World, spot: Point) -> bool:
        """Learn what every potion and scroll on the shelf is; False when nothing is new."""
        found = self.unknown(world, spot)
        if not found or self.merchant_near(world) != spot:
            return False
        for key in found:
            world.identification.learn(world.content.item(key).key)
        world.log("The merchant tells you what everything is.")
        return True

    def affordable(self, world: World, shop: Shop) -> tuple[int, int]:
        """How many goods are left, and how many of them the hero could pay for one by one."""
        goods = [key for key in shop.goods if key != SOLD]
        return len(goods), sum(self.appraiser.value(key) <= world.gold for key in goods)

    def refusal(self, world: World, spot: Point, index: int) -> str | None:
        """Why the hero can't buy this now, or None when nothing is in the way."""
        shop = world.shops.get(spot)
        if shop is None or self.merchant_near(world) != spot:
            return "No merchant here"
        key = shop.good(index)
        if key == SOLD:
            return "Sold"
        missing = self.appraiser.value(key) - world.gold
        if missing > 0:
            return f"You need {missing} more gold"
        if FoeWatch.after(world):
            return "Not with an enemy after you"
        if key != TIME_SAND and not self._has_room(world, key):
            return "Your bag is full"
        return None

    def sell(self, world: World, spot: Point, index: int, events: list[BaseEvent]) -> bool:
        if self.refusal(world, spot, index) is not None:
            return False
        shop = world.shops[spot]
        key = shop.good(index)
        price = self.appraiser.value(key)
        world.gold -= price
        world.shops[spot] = shop.without(index)
        events.append(GoldChangedEvent(-price))
        if key == TIME_SAND:
            world.log(f"You buy a Time Sand for {price} gold.")
            events.append(TimeSandBoughtEvent())
            return True
        assert world.hero.inventory is not None
        self._stacks.stow(world.hero.inventory.cells, key)
        world.log(f"You buy the {self._naming.name(world, key)} for {price} gold.")
        events += [ItemBoughtEvent(key), InventoryChangedEvent()]
        return True

    def _has_room(self, world: World, key: str) -> bool:
        assert world.hero.inventory is not None
        return self._stacks.stow(list(world.hero.inventory.cells), key) is None
