"""
Classes or Structs:
    None

Purpose:
    This package builds the terrain of each floor from a seeded random stream.
    It follows the two-pass idea of Dungeon Crawl, first a layout and then hand-made vaults.
    Every generator is pure, so whole floors can be built on worker threads.

Description:
    Eight layout Strategies derive from BaseLayoutGenerator and are looked up in LayoutRegistry.
    LevelGenerator runs the layout, stamps vaults, prunes regions, scatters obstacles and places
    stairs.
    The module re-exports the registry and the level generator for callers.
"""

from __future__ import annotations

from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.layout_registry import LayoutRegistry
from aog.world.generators.level_generator import LevelGenerator

__all__ = ["BaseLayoutGenerator", "LayoutRegistry", "LevelGenerator"]
