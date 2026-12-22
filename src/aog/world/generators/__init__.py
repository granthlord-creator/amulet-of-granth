"""
Classes or Structs:
    None

Purpose:
    This package builds the terrain of each floor from a seeded random stream.
    It follows the two-pass idea of Dungeon Crawl, first a layout and then hand-made vaults.
    Every generator is pure, so whole floors can be built on worker threads.

Description:
    Layout Strategies, including the debug arena, derive from BaseLayoutGenerator in LayoutRegistry.
    LevelGenerator runs the layout, stamps vaults, prunes regions, scatters obstacles and places
    stairs.
    The module re-exports the registry, the level generator and the arena builder for callers.
"""

from __future__ import annotations

from aog.world.generators.arena_map_builder import ArenaMapBuilder
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.layout_registry import LayoutRegistry
from aog.world.generators.level_generator import LevelGenerator

__all__ = ["ArenaMapBuilder", "BaseLayoutGenerator", "LayoutRegistry", "LevelGenerator"]
