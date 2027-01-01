"""
Classes or Structs:
    GoldSystem: Moves gold between the floor, the hero and a thief.

Purpose:
    This module makes picking up gold automatic and free.
    A thief takes a part of it, and killing the thief brings it back.
    Gold never comes from fights, so a hero who sneaks is not poorer.

Description:
    GoldSystem keeps no state, because the purse and the piles live in the world.
    BaseCommand lets it collect after every action, whatever moved the hero.
    Gold that lies in a closed coffin stays there until the lid is off.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.gold_changed_event import GoldChangedEvent
from aog.events.loot_dropped_event import LootDroppedEvent


class GoldSystem:
    def __init__(self, content: ContentRegistry) -> None:
        self._budget = content.shops.gold

    @staticmethod
    def collect(world: World, events: list[BaseEvent], spot: Point | None = None) -> bool:
        """Take the gold on a tile, or under the hero; False when none lies there."""
        amount = world.gold_piles.pop(spot or world.hero.position.point, 0)
        if not amount:
            return False
        world.gold += amount
        world.log(f"You find {amount} gold.", heard=True)
        events.append(GoldChangedEvent(amount))
        return True

    def steal(self, world: World, thief: Entity, events: list[BaseEvent]) -> bool:
        """Let a thief take its part; False when the purse is too light to be worth it."""
        if thief.monster is None or world.gold < self._budget.least_stolen:
            return False
        taken = world.gold // self._budget.stolen_part
        world.gold -= taken
        thief.monster.purse += taken
        world.log(f"The {thief.name} steals {taken} of your gold!")
        events.append(GoldChangedEvent(-taken))
        return True

    @staticmethod
    def spill(world: World, thief: Entity, events: list[BaseEvent]) -> None:
        """A dead thief drops everything it took from the purse."""
        if thief.monster is None or not thief.monster.purse:
            return
        amount, thief.monster.purse = thief.monster.purse, 0
        spot = thief.position.point
        world.gold_piles[spot] = world.gold_piles.get(spot, 0) + amount
        world.log(f"The {thief.name} drops your {amount} gold.")
        events.append(LootDroppedEvent(*spot))
