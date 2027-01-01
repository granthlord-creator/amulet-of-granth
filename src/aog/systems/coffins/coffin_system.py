"""
Classes or Structs:
    CoffinSystem: Opens coffins and gives out what lies in them.

Purpose:
    This module turns coffins into small decisions.
    Looking inside costs a turn, and in a fight that turn may be missed.
    The floor's ordinary loot lies in them, so they add no extra treasure.

Description:
    CoffinSystem is a domain service that works on the world's dictionary of closed coffins.
    An opened coffin leaves the dictionary, and its item lands on the nearest free tile.
    The dictionary is copied with the world, so rewinding closes the lid again.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.world import World
from aog.events.coffin_opened_event import CoffinOpenedEvent
from aog.events.loot_dropped_event import LootDroppedEvent
from aog.systems.loot_system import LootSystem
from aog.systems.trade.gold_system import GoldSystem

SURE_REACH = 30


class CoffinSystem:
    def __init__(self, loot: LootSystem) -> None:
        self._loot = loot

    def open(self, world: World, tile: Point, events: list[BaseEvent]) -> bool:
        """Push the lid off a closed coffin; False when there is none here."""
        if tile not in world.coffins:
            return False
        key = world.coffins.pop(tile)
        events.append(CoffinOpenedEvent(*tile))
        spot = self._loot.drop_near(world, *tile, key, SURE_REACH) if key else None
        if GoldSystem.collect(world, events, tile) and spot is None:
            return True
        if spot is None:
            world.log("You push the lid aside. The coffin is empty.")
            return True
        world.log("You push the lid aside. Something was buried here.")
        events.append(LootDroppedEvent(*spot))
        return True
