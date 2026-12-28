"""
Classes or Structs:
    WebRules: Lays webs in narrow places and burns them away.

Purpose:
    This module makes corridors near spiders something to think about.
    Webs hang where the way is narrow, so walking around them costs time.
    Fire of any kind clears a whole web at once.

Description:
    WebRules is a domain service on top of the ZoneSystem, so rewinding restores webs for free.
    It uses no random numbers and always picks the narrowest tile on the shortest way.
    Webs of spiders that wait on a floor are laid when the hero arrives there.
"""

from __future__ import annotations

from collections.abc import Collection

from aog.ai.path_finder import PathFinder
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.constants import WEB
from aog.systems.webs.constants import (
    MOST_TILES,
    NEST_REACH,
    NEST_TURNS,
    WEAVER_KIND,
    WEB_COLOR,
    WEB_TURNS,
)
from aog.systems.zones.zone_system import ZoneSystem


class WebRules:
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    def spin_before(self, world: World, spider: Entity, events: list[BaseEvent]) -> bool:
        """Web the narrowest tile between the spider and the hero; False without a free one."""
        hero = world.player.position.point
        path = PathFinder.path(world.game_map.walkable, spider.position.point, hero)
        taken = self._webbed(world)
        spots = [p for p in path[:-1] if p not in taken]
        if not spots:
            return False
        spot = min(spots, key=lambda p: (self._width(world, p), -path.index(p)))
        self._lay(world, spider, spot, WEB_TURNS, events)
        return True

    def furnish(self, world: World) -> None:
        """Hang one web near every spider that waits on this floor."""
        for spider in world.monsters():
            if spider.monster.kind != WEAVER_KIND:
                continue
            taken, (x, y) = self._webbed(world), spider.position.point
            spots = [
                (i, j)
                for i in range(x - NEST_REACH, x + NEST_REACH + 1)
                for j in range(y - NEST_REACH, y + NEST_REACH + 1)
                if self._free(world, (i, j)) and (i, j) not in taken
            ]
            narrow = [p for p in spots if self._is_passage(world, p)]
            if narrow:
                spot = min(narrow, key=lambda p: ((p[0] - x) ** 2 + (p[1] - y) ** 2, p))
                self._lay(world, spider, spot, NEST_TURNS, [])

    @staticmethod
    def burn(world: World, tiles: Collection[Point]) -> bool:
        """Fire reached these tiles; every web it touches is gone."""
        burning = [
            z for z in world.zones if z.effect_key == WEB and any(t in tiles for t in z.tiles)
        ]
        for web in burning:
            world.zones.remove(web)
        if any(world.is_visible(*tile) for web in burning for tile in web.tiles):
            world.log("The web burns away.")
        return bool(burning)

    def _lay(
        self, world: World, spider: Entity, spot: Point, turns: int, events: list[BaseEvent]
    ) -> None:
        """Cover the spot and what is open beside it, but never more than a few tiles."""
        x, y = spot
        beside = [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]
        standing = {member.position.point for member in world.party()}
        beside = [p for p in beside if self._free(world, p) and p not in standing]
        beside.sort(key=lambda p: (self._width(world, p), p))
        tiles = (spot, *beside)[:MOST_TILES]
        self._zones.create(world, spider, WEB, tiles, turns, events, color=WEB_COLOR)

    @staticmethod
    def _webbed(world: World) -> set[Point]:
        return {tile for z in world.zones if z.effect_key == WEB for tile in z.tiles}

    @staticmethod
    def _free(world: World, point: Point) -> bool:
        game_map = world.game_map
        inside = game_map.in_bounds(*point)
        return inside and bool(game_map.walkable[point]) and not game_map.is_stairs(*point)

    @staticmethod
    def _width(world: World, point: Point) -> int:
        """How many of the nine tiles around a point are open; a corridor has three."""
        x, y = point
        walkable = world.game_map.walkable
        return int(walkable[max(0, x - 1) : x + 2, max(0, y - 1) : y + 2].sum())

    @classmethod
    def _is_passage(cls, world: World, point: Point) -> bool:
        """Whether the point lies between two walls with a way through."""
        x, y = point
        across = [cls._free(world, p) for p in ((x - 1, y), (x + 1, y))]
        along = [cls._free(world, p) for p in ((x, y - 1), (x, y + 1))]
        return (all(across) and not any(along)) or (all(along) and not any(across))
