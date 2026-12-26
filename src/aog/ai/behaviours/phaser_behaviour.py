"""
Classes or Structs:
    PhaserBehaviour: Strategy for a wraith that walks through walls.

Purpose:
    This module makes stone no protection from the Frost Wraiths.
    They come straight at the player instead of going around by the doors.
    They step out of the wall before they strike, so the player can always hit back.

Description:
    PhaserBehaviour is a Strategy that runs before the ordinary chase.
    It leaves the action to ChaseAi when the open way is about as short as the straight one.
    Otherwise it picks the neighbouring tile nearest to the goal, whether it is floor or wall.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import PHASE_DETOUR
from aog.ai.path_finder import PathFinder
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent


class PhaserBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        position, hero = monster.position, world.player.position
        inside = not world.game_map.walkable[position.point]
        if position.distance_to(hero) <= 1:
            return inside and self._emerge(world, monster, events)
        if world.spotted(monster):
            monster.awareness.last_seen = hero.point
        goal = monster.awareness.last_seen or hero.point
        if position.point == goal or (not inside and self._open_way(world, monster, goal)):
            return False
        return self._step(world, monster, goal, events)

    @staticmethod
    def _open_way(world: World, monster: Entity, goal: Point) -> bool:
        """Walking there takes hardly longer than flying straight."""
        x, y = monster.position.point
        straight = max(abs(goal[0] - x), abs(goal[1] - y))
        path = PathFinder.path(world.game_map.walkable, (x, y), goal)
        return bool(path) and len(path) <= straight + PHASE_DETOUR

    def _emerge(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """Step out of the stone beside the hero; False when every such tile is taken."""
        hero = world.player.position
        spots = [
            p
            for p in self._around(world, monster)
            if world.game_map.walkable[p] and max(abs(p[0] - hero.x), abs(p[1] - hero.y)) <= 1
        ]
        if not spots:
            return False
        self._move(monster, min(spots), events)
        return True

    def _step(
        self, world: World, monster: Entity, goal: Point, events: list[BaseEvent]
    ) -> bool:
        def gap(p: Point) -> int:
            return (p[0] - goal[0]) ** 2 + (p[1] - goal[1]) ** 2

        spots = [p for p in self._around(world, monster) if gap(p) < gap(monster.position.point)]
        if not spots:
            return False
        self._move(monster, min(spots, key=lambda p: (gap(p), p)), events)
        return True

    @staticmethod
    def _around(world: World, monster: Entity) -> list[Point]:
        """Free neighbouring tiles, walls included, but never the edge of the map."""
        (x, y), game_map = monster.position.point, world.game_map
        near = [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
        return [
            p
            for p in near
            if 0 < p[0] < game_map.width - 1
            and 0 < p[1] < game_map.height - 1
            and world.blocker_at(*p) is None
        ]

    @staticmethod
    def _move(monster: Entity, spot: Point, events: list[BaseEvent]) -> None:
        events.append(EntityMovedEvent(monster.eid, *monster.position.point))
        monster.position.move_to(*spot)
