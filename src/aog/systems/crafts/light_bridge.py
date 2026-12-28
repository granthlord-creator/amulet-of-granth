"""
Classes or Structs:
    LightBridge: The beam of Holy Ground between a Paladin and their Echo.

Purpose:
    This module says which tiles the beam covers and whom it keeps out.
    The beam moves with both ends, so its tiles are worked out again after every move.
    With Toll it is a wall for enemies, although everyone can still strike across it.

Description:
    LightBridge is stateless, and the beam itself is a normal GroundZone with its own key.
    The line follows Bresenham's algorithm, and a wide beam adds the tiles beside it.
    Walls don't break the light, but only floor tiles become holy.
"""

from __future__ import annotations

from itertools import pairwise

import tcod

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.echo.constants import LIGHT_BRIDGE

WIDE, TOLL = "wide", "toll"


class LightBridge:
    @staticmethod
    def of(world: World) -> GroundZone | None:
        return next((z for z in world.zones if z.effect_key == LIGHT_BRIDGE), None)

    @staticmethod
    def line(start: Point, end: Point) -> list[Point]:
        """The tiles from one end to the other, both included."""
        return [(int(x), int(y)) for x, y in tcod.los.bresenham(start, end).tolist()]

    @classmethod
    def tiles(cls, world: World, start: Point, end: Point, wide: bool) -> tuple[Point, ...]:
        found = dict.fromkeys(cls.line(start, end))
        if wide:
            for x, y in list(found):
                found.update(dict.fromkeys(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))))
        game_map = world.game_map
        return tuple(t for t in found if game_map.in_bounds(*t) and bool(game_map.walkable[t]))

    @classmethod
    def stretch(cls, world: World, zone: GroundZone, start: Point, end: Point) -> None:
        zone.tiles = cls.tiles(world, start, end, bool(zone.data.get(WIDE)))
        zone.turns_left = 2

    @classmethod
    def banish(cls, world: World) -> None:
        world.zones = [z for z in world.zones if z.effect_key != LIGHT_BRIDGE]

    @classmethod
    def closed_to(cls, world: World, monster: Entity) -> tuple[Point, ...]:
        """The tiles this enemy may not enter; one that stands in the beam may leave it."""
        zone = cls.of(world) if world.zones else None
        if zone is None or not zone.data.get(TOLL) or zone.covers(monster.position.point):
            return ()
        return zone.tiles

    @classmethod
    def turn_back(
        cls, world: World, monster: Entity, start: Point, events: list[BaseEvent]
    ) -> None:
        """Stop an enemy at the edge of a Toll beam that it was about to cross."""
        zone, here = cls.of(world) if world.zones else None, monster.position.point
        if zone is None or not zone.data.get(TOLL) or here == start or zone.covers(start):
            return
        way = cls.line(start, here)
        if not any(cls._shuts(zone, a, b) for a, b in pairwise(way)):
            return
        last = start
        for tile in way[1:]:
            if cls._shuts(zone, last, tile) or world.blocker_at(*tile) is not None:
                break
            last = tile
        events.append(EntityMovedEvent(monster.eid, *here))
        monster.position.move_to(*last)

    @staticmethod
    def _shuts(zone: GroundZone, start: Point, end: Point) -> bool:
        """Whether one step enters the beam or slips between two of its corners."""
        corners = (start[0], end[1]), (end[0], start[1])
        return zone.covers(end) or all(zone.covers(corner) for corner in corners)
