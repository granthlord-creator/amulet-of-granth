"""
Classes or Structs:
    ShopPlacer: Carves the niche of a merchant into a wall.

Purpose:
    This module finds a place where a merchant is never in the way.
    A niche lies in the wall behind the last row of a room, so no path is ever blocked.
    The merchant can be reached on foot on every floor that has one.

Description:
    ShopPlacer turns one wall tile above walkable ground into the merchant's counter.
    It prefers solid walls beside open ground and takes any wall if there are none.
    It changes the map before anybody has seen it and draws from the given random stream.
"""

from __future__ import annotations

import random

import numpy as np

from aog.core.types import Point
from aog.ecs.floor_state import FloorState
from aog.world.game_map import GameMap
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

OPEN_ENOUGH = 5


class ShopPlacer:
    @classmethod
    def carve(cls, floor: FloorState, rng: random.Random) -> Point | None:
        """Make the niche and return its tile; None when the floor has no fitting wall."""
        game_map = floor.game_map
        spots = cls._spots(floor)
        if not spots:
            return None
        spot = rng.choice(spots)
        game_map.biome[spot] = game_map.biome[cls.front(spot)]
        game_map.put_prop(spot, PropType.MERCHANT)
        game_map.finalize()
        return spot

    @staticmethod
    def front(spot: Point) -> Point:
        """The tile a customer stands on."""
        return spot[0], spot[1] + 1

    @classmethod
    def _spots(cls, floor: FloorState) -> list[Point]:
        game_map = floor.game_map
        reached = game_map.distances_from(*game_map.start) < np.iinfo(np.int32).max
        ground = game_map.common & (game_map.tiles == TileType.FLOOR) & reached
        taken = {game_map.start, *floor.items, *floor.altars, *floor.portals}
        walls = game_map.tiles[1:-1, 1:-2] == TileType.WALL
        found = np.argwhere(walls & ground[1:-1, 2:-1]) + 1
        spots = [(int(x), int(y)) for x, y in found]
        spots = [spot for spot in spots if cls.front(spot) not in taken]
        solid = [spot for spot in spots if cls._is_niche(game_map, spot)]
        return solid or spots

    @staticmethod
    def _is_niche(game_map: GameMap, spot: Point) -> bool:
        """Walls behind and beside the merchant, and room in front for more than a corridor."""
        x, y = spot
        behind = game_map.tiles[x - 1 : x + 2, y - 1] == TileType.WALL
        beside = game_map.tiles[[x - 1, x + 1], y] == TileType.WALL
        room = game_map.walkable[x - 1 : x + 2, y + 1 : y + 3]
        return bool(behind.all() and beside.all() and np.count_nonzero(room) >= OPEN_ENOUGH)
