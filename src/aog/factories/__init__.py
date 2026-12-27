"""
Classes or Structs:
    None

Purpose:
    This package creates things from data: content, monsters, the player, loot, floors and worlds.
    Construction logic lives here so systems never parse data or assemble entities themselves.
    Every factory takes its random stream explicitly, keeping creation deterministic.

Description:
    ContentLoader reads the JSON data and the entity factories build components from templates.
    DungeonFactory and FloorPopulator generate persistent floors, and WorldFactory starts a run.
    The module re-exports the factories most callers need.
"""

from __future__ import annotations

from aog.factories.content_loader import ContentLoader
from aog.factories.load_content_job import LoadContentJob
from aog.factories.world_factory import WorldFactory

__all__ = ["ContentLoader", "LoadContentJob", "WorldFactory"]
