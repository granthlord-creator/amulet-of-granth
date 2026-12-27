"""
Classes or Structs:
    ElementWall: Hits every enemy that steps into an Elemental Wall.

Purpose:
    This module makes a wall of fire, frost or wind something to walk around.
    Each step into it hurts and marks, so the Bolt's next element can react.
    The hero walks through it unharmed.

Description:
    Every tile of the wall is its own ground zone with a fixed power and element.
    FloorTraps calls crossed after every action in which an enemy may have moved.
    The wall uses the same strike as the other abilities but never switches elements.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.elements.constants import WALL
from aog.systems.elements.element_strike import ElementStrike


class ElementWall:
    def __init__(self, strike: ElementStrike) -> None:
        self._strike = strike

    def crossed(
        self, world: World, monster: Entity, start: Point, events: list[BaseEvent]
    ) -> None:
        """Settle one action of an enemy that began it on the start tile."""
        here = monster.position.point
        if here == start or not monster.alive:
            return
        wall = next((z for z in world.zones if z.effect_key == WALL and z.covers(here)), None)
        if wall is None:
            return
        hero = world.actor(wall.owner_eid) or world.hero
        element = str(wall.data["element"])
        self._strike.hit(world, hero, monster, element, wall.power, "Elemental Wall", events)
