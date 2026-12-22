"""
Classes or Structs:
    None

Purpose:
    This package holds the pieces of terrain that mixed floors are assembled from.
    Caves, halls, ruins, cells, rings and small mazes each live in their own file.
    Layouts and the feature blender ask the registry for a varied selection.

Description:
    Every region is a BaseRegion Strategy that fills one RegionBox.
    RegionRegistry owns the instances and deals them by weight.
    The module re-exports the names that layouts need.
"""

from __future__ import annotations

from aog.world.generators.regions.base_region import BaseRegion, RegionBox
from aog.world.generators.regions.region_registry import RegionRegistry

__all__ = ["BaseRegion", "RegionBox", "RegionRegistry"]
