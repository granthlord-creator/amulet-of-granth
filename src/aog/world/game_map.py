"""
Classes or Structs:
    GameMap: Terrain of one floor, with tile, biome, decor and variant arrays.

Purpose:
    This module stores the shape of a level once generation has finished.
    Movement, sight, pathfinding and painting all read from it.
    Because it never changes after generation, every world snapshot can share it.

Description:
    GameMap holds numpy arrays indexed by x then y, plus stairs, vault spots and staged scenes.
    The finalize method rebuilds the walkable and transparent masks from the TileRegistry.
    Its deepcopy hook returns itself, which keeps rewind snapshots small and fast.
"""

from __future__ import annotations

from copy import copy
from typing import Any

import numpy as np
import tcod

from aog.core.types import Point
from aog.world.placed_scene import PlacedScene
from aog.world.prop_type import TALL_PROPS, PropType
from aog.world.tile_registry import TileRegistry
from aog.world.tile_type import TileType


class GameMap:
    """Immutable-after-generation terrain. Arrays are indexed [x, y]."""

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.tiles = np.full((width, height), TileType.WALL, dtype=np.int8)
        self.biome = np.zeros((width, height), dtype=np.int8)
        self.variant = np.zeros((width, height), dtype=np.int8)
        self.decor = np.zeros((width, height), dtype=np.int8)
        self.prop = np.zeros((width, height), dtype=np.int8)
        self.layout = ""
        self.theme = ""
        self.stairs_down: Point | None = None
        self.stairs_up: Point | None = None
        self.start: Point = (0, 0)
        self.loot_spots: list[Point] = []
        self.monster_spots: list[Point] = []
        self.guest_spots: list[tuple[Point, str]] = []
        self.lair_spots: list[Point] = []
        self.reserved = np.zeros((width, height), dtype=bool)
        self.scenes: list[PlacedScene] = []
        self.area_ground: list[Point] = []
        self.walkable = np.zeros((width, height), dtype=bool)
        self.transparent = np.zeros((width, height), dtype=bool)
        self._ground: GameMap | None = None

    def __deepcopy__(self, memo: dict[int, Any]) -> GameMap:
        return self

    @property
    def ground(self) -> GameMap:
        """The map itself, without anything that only stands on it for a while."""
        return self._ground or self

    def closed_at(self, spots: tuple[Point, ...]) -> GameMap:
        """A view of this map in which some tiles let neither feet nor shots through."""
        if not spots:
            return self
        made = copy(self)
        made.walkable, made.transparent = self.walkable.copy(), self.transparent.copy()
        for spot in spots:
            made.walkable[spot] = made.transparent[spot] = False
        made._ground = self
        return made

    def finalize(self) -> None:
        self.walkable = TileRegistry.walkable_mask(self.tiles)
        self.transparent = TileRegistry.transparent_mask(self.tiles)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    @property
    def braziers(self) -> list[Point]:
        return [(int(x), int(y)) for x, y in np.argwhere(self.tiles == TileType.BRAZIER)]

    @property
    def coffins(self) -> list[Point]:
        """Every coffin that can be opened, closed or not."""
        found = (self.tiles == TileType.FURNITURE) & (self.prop == PropType.COFFIN)
        return [(int(x), int(y)) for x, y in np.argwhere(found)]

    def put_prop(self, point: Point, prop: PropType) -> None:
        """Stand an object on a tile; tall ones also block the view."""
        self.tiles[point] = TileType.OBSTACLE if prop in TALL_PROPS else TileType.FURNITURE
        self.prop[point] = prop

    @property
    def common(self) -> np.ndarray:
        """Walkable ground outside the hand-made rooms."""
        return self.walkable & ~self.reserved

    def tile_at(self, x: int, y: int) -> TileType:
        return TileType(int(self.tiles[x, y]))

    def is_stairs(self, x: int, y: int) -> bool:
        return self.tile_at(x, y).is_stairs

    def distances_from(self, x: int, y: int) -> np.ndarray:
        """Walking distance (2 per straight step, 3 per diagonal) from one tile."""
        dist = tcod.path.maxarray((self.width, self.height), dtype=np.int32)
        dist[x, y] = 0
        tcod.path.dijkstra2d(dist, self.walkable.astype(np.int32), 2, 3, out=dist)
        return dist
