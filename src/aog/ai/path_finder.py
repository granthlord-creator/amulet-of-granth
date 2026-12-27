"""
Classes or Structs:
    PathFinder: Thin helper around tcod pathfinding for monsters and the player's autopilot.

Purpose:
    This module gives every mover the same way to find a route on the map.
    Monsters chasing you, click-to-move and auto-attack all need A star paths around blockers.
    Auto-explore needs a Dijkstra distance map towards many goals at once.

Description:
    PathFinder builds cost arrays from the map's walkable mask and blocks the given tiles.
    The path method runs tcod's A star with diagonal cost one point four one.
    The distance_map method runs tcod's Dijkstra with straight cost two and diagonal cost three.
"""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import tcod

from aog.core.types import Point


class PathFinder:
    @staticmethod
    def path(
        walkable: np.ndarray, start: Point, goal: Point, blocked: Iterable[Point] = ()
    ) -> list[Point]:
        cost = walkable.astype(np.int8)
        for point in blocked:
            cost[point] = 0
        steps = tcod.path.AStar(cost, diagonal=1.41).get_path(start[0], start[1], goal[0], goal[1])
        return [(int(x), int(y)) for x, y in steps]

    @staticmethod
    def distance_map(walkable: np.ndarray, goals: np.ndarray) -> np.ndarray:
        dist = tcod.path.maxarray(walkable.shape, dtype=np.int32)
        dist[goals] = 0
        tcod.path.dijkstra2d(dist, walkable.astype(np.int32), 2, 3, out=dist)
        return dist

    @staticmethod
    def unreachable(distance: int) -> bool:
        return distance >= np.iinfo(np.int32).max
