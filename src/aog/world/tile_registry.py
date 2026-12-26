"""
Classes or Structs:
    TileProperties: Frozen movement and sight flags for one tile type.
    TileRegistry: Flyweight table of tile properties with numpy lookup arrays.

Purpose:
    This module says which tiles can be walked on and which can be seen through.
    The map stores only small integers, and the shared flags live here once.
    Vectorised lookups turn a whole tile array into masks in one step.

Description:
    TileRegistry implements the Flyweight pattern over TileType.
    It builds boolean lookup tables indexed by tile id, so masks are a single numpy take.
    Obstacles such as pillars block both movement and sight, while stairs behave like floor.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from aog.world.tile_type import TileType


@dataclass(frozen=True, slots=True)
class TileProperties:
    walkable: bool
    transparent: bool


TILE_PROPERTIES: dict[TileType, TileProperties] = {
    TileType.WALL: TileProperties(False, False),
    TileType.FLOOR: TileProperties(True, True),
    TileType.OBSTACLE: TileProperties(False, False),
    TileType.STAIRS_DOWN: TileProperties(True, True),
    TileType.STAIRS_UP: TileProperties(True, True),
    TileType.BRAZIER: TileProperties(False, True),
    TileType.FURNITURE: TileProperties(False, True),
}


class TileRegistry:
    """Shared, read-only tile properties."""

    _WALKABLE = np.array([TILE_PROPERTIES[t].walkable for t in TileType], dtype=bool)
    _TRANSPARENT = np.array([TILE_PROPERTIES[t].transparent for t in TileType], dtype=bool)

    @staticmethod
    def properties(tile: TileType) -> TileProperties:
        return TILE_PROPERTIES[tile]

    @classmethod
    def walkable_mask(cls, tiles: np.ndarray) -> np.ndarray:
        return cls._WALKABLE[tiles]

    @classmethod
    def transparent_mask(cls, tiles: np.ndarray) -> np.ndarray:
        return cls._TRANSPARENT[tiles]
