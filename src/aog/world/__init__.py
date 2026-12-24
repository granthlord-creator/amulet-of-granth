"""
Classes or Structs:
    None

Purpose:
    This package owns the dungeon terrain: tiles, maps and the level generators.
    Terrain is created once per floor and never changes after generation.
    It also remembers which tiles the player has explored on each floor.

Description:
    The module re-exports GameMap, the tile and decor enums and the tile registry.
    Generators live in the generators subpackage and are pure, seeded Strategies.
    ExplorationMemory is client-side knowledge and is not part of rewindable state.
"""

from __future__ import annotations

from aog.world.decor_type import DecorType
from aog.world.exploration_memory import ExplorationMemory
from aog.world.game_map import GameMap
from aog.world.tile_registry import TileRegistry
from aog.world.tile_type import TileType

__all__ = ["DecorType", "ExplorationMemory", "GameMap", "TileRegistry", "TileType"]
