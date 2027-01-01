"""
Classes or Structs:
    FloorTraps: Tells every trap on the floor that an enemy has moved.

Purpose:
    This module gathers the things that react to a step.
    Caltrops and an Elemental Wall both hurt enemies that walk onto them.
    Time only has to know one place instead of each of them.

Description:
    FloorTraps implements the Composite pattern over the two kinds of trap.
    TimeSystem calls crossed after every action in which an enemy may have moved.
    Caltrops come first, and a dead enemy triggers nothing more.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.caltrops import Caltrops
from aog.systems.crafts.sticky_tar import StickyTar
from aog.systems.elements.element_wall import ElementWall
from aog.systems.faith.thicket import Thicket


class FloorTraps:
    def __init__(
        self, caltrops: Caltrops, wall: ElementWall, tar: StickyTar, thicket: Thicket
    ) -> None:
        self._traps = (caltrops, wall, tar, thicket)

    def crossed(
        self, world: World, monster: Entity, start: Point, events: list[BaseEvent]
    ) -> None:
        """Settle one action of an enemy that began it on the start tile."""
        for trap in self._traps:
            trap.crossed(world, monster, start, events)
