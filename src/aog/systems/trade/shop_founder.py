"""
Classes or Structs:
    ShopFounder: Opens the shops of floors that were just made.

Purpose:
    This module brings merchants into a new part of the world.
    Their goods depend on who the hero is, so they can't be part of the floor's own plan.
    Shops never close and never refill, so this happens only once.

Description:
    ShopFounder asks the ShopPlanner for the shop, the ShopPlacer for a niche and the stocker
    for goods.
    Every floor uses random streams of its own, so nothing else about the floor changes.
    FloorSystem calls it right after the DungeonFactory.
"""

from __future__ import annotations

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.factories.shop_placer import ShopPlacer
from aog.factories.shop_planner import ShopPlanner
from aog.systems.trade.shop_stocker import ShopStocker


class ShopFounder:
    def __init__(self, content: ContentRegistry, stocker: ShopStocker) -> None:
        self._content = content
        self._planner = ShopPlanner(content)
        self._stocker = stocker

    def found(self, seed: int, hero: Entity, floors: dict[int, FloorState]) -> None:
        for number, floor in floors.items():
            key = self._planner.on_floor(seed, number)
            if not key:
                continue
            spot = ShopPlacer.carve(floor, derive_rng(seed, f"shop_spot:{number}"))
            if spot is not None:
                kind, rng = self._content.shops.kinds[key], derive_rng(seed, f"goods:{number}")
                floor.shops[spot] = self._stocker.stock(kind, number, hero, rng)
