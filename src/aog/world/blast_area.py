"""
Classes or Structs:
    BlastArea: Works out which tiles a blast, cloud or splash can reach.

Purpose:
    A blast should fill the room it goes off in and stop at the walls around it.
    Damage, warnings, aiming previews and pictures all have to agree about that.
    Every area in the game therefore asks this one class.

Description:
    BlastArea is a stateless helper that floods open tiles outwards from the middle.
    The flood never leaves the square of the blast, but it does pass around pillars and corners.
    An area aimed at a wall spreads only on the side that it came from.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from aog.core.types import Point
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType


class BlastArea:
    @classmethod
    def square(
        cls, game_map: GameMap, center: Point, radius: int, origin: Point | None = None
    ) -> tuple[Point, ...]:
        """Open tiles within radius of the center that connect to it, row by row."""
        cx, cy = center
        reach = range(-radius, radius + 1)
        within = [(cx + dx, cy + dy) for dy in reach for dx in reach]
        source: Point | None = center
        if not cls.is_open(game_map, center):
            source = cls._near_side(game_map, center, origin) if radius else None
        if source is None:
            return ()
        found = cls.reached(game_map, within, (source,))
        return tuple(tile for tile in within if tile in found)

    @classmethod
    def reached(
        cls, game_map: GameMap, within: Iterable[Point], sources: Iterable[Point]
    ) -> set[Point]:
        """The open tiles among those given that connect to one of the sources."""
        free = {tile for tile in within if cls.is_open(game_map, tile)}
        waiting = [tile for tile in sources if cls.is_open(game_map, tile)]
        found = set(waiting)
        while waiting:
            for tile in cls.around(waiting.pop()):
                if tile in free and tile not in found:
                    found.add(tile)
                    waiting.append(tile)
        return found

    @staticmethod
    def is_open(game_map: GameMap, tile: Point) -> bool:
        """Whether a blast can spread here; braziers are low enough to be passed."""
        if not game_map.in_bounds(*tile):
            return False
        return bool(game_map.walkable[tile]) or bool(game_map.tiles[tile] == TileType.BRAZIER)

    @staticmethod
    def around(tile: Point) -> Iterator[Point]:
        x, y = tile
        return ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)

    @classmethod
    def _near_side(cls, game_map: GameMap, wall: Point, origin: Point | None) -> Point | None:
        """The open tile beside a wall that is closest to where the attack came from."""
        beside = [tile for tile in cls.around(wall) if cls.is_open(game_map, tile)]
        if origin is None or not beside:
            return None
        ox, oy = origin
        return min(beside, key=lambda t: ((t[0] - ox) ** 2 + (t[1] - oy) ** 2, t))
