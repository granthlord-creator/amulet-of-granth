"""
Classes or Structs:
    SeekingFlight: The way of an arrow that already knows whom it will hit.

Purpose:
    This module lets the arrows of a Ranger's Echo fly around corners.
    Their targets may stand out of sight, where a normal shot breaks on the first wall.
    Such an arrow must also be fast enough that nobody can step aside in the meantime.

Description:
    SeekingFlight uses the same path finding as the monsters, but only around walls.
    Other enemies are no obstacle, because a seeking shot passes everyone but its target.
    The speed grows with the way, so every arrow arrives within one slice of time.
"""

from __future__ import annotations

from aog.ai.path_finder import PathFinder
from aog.core.types import Point
from aog.ecs.world import World

SEEKING_SPEED = 60
# A slice of time is a quarter of a turn, so this covers the whole way in one.
SLICES_PER_TURN = 4


class SeekingFlight:
    @staticmethod
    def path(world: World, start: Point, goal: Point) -> tuple[Point, ...]:
        return tuple(PathFinder.path(world.game_map.walkable, start, goal))

    @staticmethod
    def speed(path: tuple[Point, ...]) -> int:
        return max(SEEKING_SPEED, len(path) * SLICES_PER_TURN)
