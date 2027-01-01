"""
Classes or Structs:
    PortalNames: Words for the portals on a floor.

Purpose:
    This module tells the player where a portal leads.
    The prompt, the maps, the travel list and the tooltip all use the same words.
    Nobody should have to step through a strange light to find out.

Description:
    PortalNames only reads the world and the names of its places.
    The way out of the temple names the floor it leads back to.
    All methods are static, so there is nothing to build.
"""

from __future__ import annotations

from aog.content.places import TEMPLE
from aog.core.types import Point
from aog.ecs.world import World

PORTAL_COLOR = (255, 232, 160)
SHORT = "Temple"


class PortalNames:
    @staticmethod
    def goal(world: World, spot: Point) -> str | None:
        """Where the portal on a tile leads, or None when there is none."""
        target = world.portals.get(spot)
        if target is None:
            return None
        name = world.content.place_name(target)
        return f"the{name[3:]}" if target == TEMPLE else name

    @classmethod
    def label(cls, world: World, spot: Point) -> str | None:
        goal = cls.goal(world, spot)
        return f"Portal to {goal}" if goal is not None else None
