"""
Classes or Structs:
    TravelPlanner: Works out where a click on the map leads and the route to get there.

Purpose:
    This module turns a rough click on a small map into a sensible trip.
    A click on a wall or beside a corridor goes to the nearest place the hero can reach.
    It also finds the way to the stairs down once the player has seen them.

Description:
    TravelPlanner reads the GameSession and searches with the PathFinder, but never acts itself.
    Clicks prefer known stairs and items close by, then the nearest reachable explored tile.
    The last route is cached by tile and timeline revision, because hovering asks every frame.
"""

from __future__ import annotations

from collections.abc import Hashable

import numpy as np

from aog.ai.path_finder import PathFinder
from aog.content import modifier_keys as mk
from aog.core.types import Point
from aog.factories.shop_placer import ShopPlacer
from aog.states.playing.game_session import GameSession
from aog.ui.portal_names import PortalNames

SNAP_TILES = 3
MARK_TILES = 1


class TravelPlanner:
    def __init__(self, session: GameSession) -> None:
        self._session = session
        self._key: Hashable = None
        self._route: tuple[Point, ...] = ()

    @property
    def senses_items(self) -> bool:
        session = self._session
        return session.rules.modifiers.of(session.world.player).has(mk.SENSE_TREASURE)

    def path_to(self, tile: Point) -> list[Point]:
        """The way to exactly this tile over explored ground, or nothing."""
        world, explored = self._session.world, self._session.explored
        if not (explored[tile] and world.game_map.walkable[tile]):
            return []
        seen = [m.position.point for m in world.monsters() if world.is_visible(*m.position.point)]
        blocked = [spot for spot in seen if spot != tile]
        return PathFinder.path(
            world.game_map.walkable & explored, world.player.position.point, tile, blocked
        )

    def route_near(self, tile: Point) -> tuple[Point, ...]:
        """The way to the best spot close to a tile clicked on a map."""
        world = self._session.world
        key = (tile, id(world), world.floor, self._session.timeline.revision)
        if key != self._key:
            goal = self._goal_near(tile)
            self._route = tuple(self.path_to(goal)) if goal is not None else ()
            self._key = key
        return self._route

    def way_out(self) -> Point | None:
        """The stairs down once they are known, or the portal of a place without stairs."""
        world = self._session.world
        return next(iter(world.portals)) if world.in_temple else self.known_stairs_down()

    def known_stairs_down(self) -> Point | None:
        stairs = self._session.world.game_map.stairs_down
        return stairs if stairs is not None and self._session.explored[stairs] else None

    def name_near(self, tile: Point) -> str | None:
        """What the map marks at or right beside a tile."""
        world, naming = self._session.world, self._session.rules.naming
        for monster in world.monsters():
            spot = monster.position.point
            if world.spotted(monster) and self._distance(spot, tile) <= MARK_TILES:
                return monster.name
        mark = self._mark_near(tile, self.senses_items)
        if mark is None:
            return None
        if mark == world.game_map.stairs_down:
            return "Stairs down"
        if mark == world.game_map.stairs_up:
            return "Stairs up"
        if mark in world.portals:
            return PortalNames.label(world, mark)
        if mark in world.shops:
            return world.content.shops.kinds[world.shops[mark].kind].name
        return naming.name(world, world.floor_items[mark])

    def _mark_near(self, tile: Point, senses_items: bool = False) -> Point | None:
        world, explored = self._session.world, self._session.explored
        stairs = (world.game_map.stairs_down, world.game_map.stairs_up)
        marks = [spot for spot in stairs if spot is not None and explored[spot]]
        marks += [spot for spot in world.floor_items if senses_items or explored[spot]]
        marks += [spot for spot in (*world.shops, *world.portals) if explored[spot]]
        near = [spot for spot in marks if self._distance(spot, tile) <= MARK_TILES]
        return min(near, key=lambda spot: self._distance(spot, tile), default=None)

    def _goal_near(self, tile: Point) -> Point | None:
        world = self._session.world
        walk = world.game_map.walkable & self._session.explored
        for monster in world.monsters():
            if world.is_visible(*monster.position.point):
                walk[monster.position.point] = False
        start = np.zeros_like(walk)
        start[world.player.position.point] = True
        reach = PathFinder.distance_map(walk, start)
        mark = self._mark_near(tile)
        if mark in world.shops:
            mark = ShopPlacer.front(mark)
        if mark is not None and not PathFinder.unreachable(int(reach[mark])):
            return mark
        x, y = tile
        near = [
            (spot_x, spot_y)
            for spot_x in range(x - SNAP_TILES, x + SNAP_TILES + 1)
            for spot_y in range(y - SNAP_TILES, y + SNAP_TILES + 1)
            if world.game_map.in_bounds(spot_x, spot_y)
            and walk[spot_x, spot_y]
            and not PathFinder.unreachable(int(reach[spot_x, spot_y]))
        ]
        return min(near, key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2, default=None)

    @staticmethod
    def _distance(a: Point, b: Point) -> int:
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]))
