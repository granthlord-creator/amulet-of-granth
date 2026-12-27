"""
Classes or Structs:
    None

Purpose:
    This module holds the numbers that shape generated levels.
    Map size, minimum floor area and retry counts are tuned here.
    Generators import these instead of repeating magic numbers.

Description:
    MAP_WIDTH and MAP_HEIGHT give the size of every level in tiles.
    MIN_FLOOR_TILES is the smallest open area a layout may produce before it is retried.
    The layouts listed in OPEN_LAYOUTS get twice the obstacle density and the maze gets none.
"""

from __future__ import annotations

MAP_WIDTH = 72
MAP_HEIGHT = 46
MIN_FLOOR_TILES = 350
GENERATION_ATTEMPTS = 20
SCENE_ATTEMPTS = 6
VAULT_PLACEMENT_ATTEMPTS = 60
OPEN_LAYOUTS: frozenset[str] = frozenset({"caves", "hall", "city", "cross"})
UNBLENDED_LAYOUTS: frozenset[str] = frozenset(
    {
        "arena",
        "mosaic",
        "throne_hall",
        "catacombs",
        "cathedral",
        "queens_hall",
    }
)
FIXED_LAYOUTS: frozenset[str] = frozenset({"arena", "throne_hall", "queens_hall"})
STAIRS_DOWN_PERCENTILE = 65
TILE_VARIANTS = 4
