"""
Classes or Structs:
    TileType: Integer enum of the terrain kinds stored in a map's tile array.

Purpose:
    This module names the small integers that make up a level's terrain.
    Maps store tiles as an int8 numpy array, so names are needed to read the code.
    It keeps wall, floor, obstacle and both stair kinds consistent everywhere.

Description:
    TileType is an IntEnum, so its members compare equal to the raw array values.
    Properties such as walkable and transparent are looked up in TileRegistry.
    The values never change because saved games and tests depend on them.
"""

from __future__ import annotations

from enum import IntEnum


class TileType(IntEnum):
    WALL = 0
    FLOOR = 1
    OBSTACLE = 2
    STAIRS_DOWN = 3
    STAIRS_UP = 4
    BRAZIER = 5
    FURNITURE = 6

    @property
    def is_stairs(self) -> bool:
        return self in (TileType.STAIRS_DOWN, TileType.STAIRS_UP)
