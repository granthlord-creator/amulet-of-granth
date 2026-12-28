"""
Classes or Structs:
    SeekingFlight: The way of an arrow that already knows whom it will hit.

Purpose:
    This module lets the arrows of a Ranger's Echo fly around corners.
    Their targets may have moved out of sight since the erased turn.
    Such an arrow would otherwise break on the first wall and waste the Echo.

Description:
    SeekingFlight uses the same path finding as the monsters, around walls and other enemies.
    It returns a flight path in the form that ProjectileSystem expects.
    SEEKING_SPEED is high enough that the target can't step aside in the meantime.
"""

from __future__ import annotations

from aog.ai.path_finder import PathFinder
from aog.core.types import Point
from aog.ecs.world import World

SEEKING_SPEED = 60


class SeekingFlight:
    @staticmethod
    def path(world: World, start: Point, goal: Point) -> tuple[Point, ...]:
        others = [m.position.point for m in world.monsters() if m.position.point != goal]
        return tuple(PathFinder.path(world.game_map.walkable, start, goal, others))
