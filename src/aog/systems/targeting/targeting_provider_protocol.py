"""
Classes or Structs:
    TargetingProviderProtocol: The interface any aimed action offers to the targeting overlay.

Purpose:
    This module lets the mouse targeting screen work for both spells and ranged weapons.
    The interface only needs a preview of what aiming at a tile would do.
    New kinds of aimed action can plug in without touching the targeting screen.

Description:
    TargetingProviderProtocol is a typing Protocol with a single preview method.
    SpellRegistry and RangedSystem both satisfy it.
    Previews are pure queries and never change the world.
"""

from __future__ import annotations

from typing import Protocol

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.targeting.target_preview import TargetPreview


class TargetingProviderProtocol(Protocol):
    def preview(self, world: World, player: Entity, key: str, tile: Point) -> TargetPreview:
        """Describe what aiming the action named by key at tile would cover."""
        ...
