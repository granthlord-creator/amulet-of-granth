"""
Classes or Structs:
    AutoExploreStrategy: Chooses the player's next auto-explore step.

Purpose:
    This module lets the player explore a floor with one key.
    It walks to the nearest unvisited item, otherwise to the nearest unexplored edge.
    It stops as soon as an enemy is in sight, an item is reached or nothing is left.

Description:
    AutoExploreStrategy implements the Strategy pattern and only chooses, never acts.
    It builds a Dijkstra distance map from every goal tile with PathFinder and steps downhill.
    The answer is an AutoDecision that the caller turns into a normal MoveCommand.
"""

from __future__ import annotations

import numpy as np

from aog.ai.auto_decision import AutoDecision
from aog.ai.constants import STOP_BLOCKED, STOP_DONE, STOP_ENEMY, STOP_ITEM
from aog.ai.path_finder import PathFinder
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World


class AutoExploreStrategy:
    @staticmethod
    def visible_monsters(world: World) -> list[Entity]:
        return [m for m in world.monsters() if world.spotted(m)]

    @staticmethod
    def visible_hints(world: World) -> set[tuple[int, int]]:
        """Floor and id of every hidden monster whose hint is in view."""
        return {
            (world.floor, m.eid)
            for m in world.monsters()
            if m.awareness.lurking and world.is_visible(*m.position.point)
        }

    def decide(self, world: World, explored: np.ndarray, ignore_items: set[Point]) -> AutoDecision:
        here = world.player.position.point
        if self.visible_monsters(world):
            return AutoDecision.stop(STOP_ENEMY)
        if here in world.floor_items and here not in ignore_items:
            return AutoDecision.stop(STOP_ITEM)
        walk = world.game_map.walkable & explored
        goals = walk & self._next_to_unseen(explored)
        for spot in world.floor_items:
            if explored[spot] and spot not in ignore_items:
                goals[spot] = True
        if not goals.any():
            return AutoDecision.stop(STOP_DONE)
        dist = PathFinder.distance_map(walk, goals)
        if PathFinder.unreachable(int(dist[here])):
            return AutoDecision.stop(STOP_DONE)
        step = self._downhill(world, dist)
        return AutoDecision.stop(STOP_BLOCKED) if step is None else AutoDecision.step(*step)

    @staticmethod
    def _next_to_unseen(explored: np.ndarray) -> np.ndarray:
        unseen = ~explored
        near = np.zeros_like(unseen)
        near[1:, :] |= unseen[:-1, :]
        near[:-1, :] |= unseen[1:, :]
        near[:, 1:] |= unseen[:, :-1]
        near[:, :-1] |= unseen[:, 1:]
        return near

    @staticmethod
    def _downhill(world: World, dist: np.ndarray) -> Point | None:
        px, py = world.player.position.point
        best, best_distance = None, dist[px, py]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == dy == 0:
                    continue
                x, y = px + dx, py + dy
                if not world.game_map.in_bounds(x, y) or world.blocker_at(x, y) is not None:
                    continue
                if dist[x, y] < best_distance:
                    best, best_distance = (dx, dy), dist[x, y]
        return best
