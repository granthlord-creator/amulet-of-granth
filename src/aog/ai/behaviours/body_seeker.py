"""
Classes or Structs:
    BodySeeker: Finds the nearest body and walks a monster towards it.

Purpose:
    This module holds what every eater of the dead has in common.
    Ghouls and Bone Collectors look for bodies in the same way.
    They only differ in when they are hungry and in what a meal does.

Description:
    BodySeeker is a stateless helper used by the feeding behaviour Strategies.
    It asks the World for bodies and the PathFinder for a way around everybody else.
    A long detour or a blocked step makes it give up, so the monster fights instead.
"""

from __future__ import annotations

from aog.ai.path_finder import PathFinder
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent


class BodySeeker:
    @staticmethod
    def nearest(world: World, monster: Entity, reach: int) -> Entity | None:
        position = monster.position
        meals = [b for b in world.remains() if b.position.distance_to(position) <= reach]
        return min(meals, key=lambda b: (b.position.distance_to(position), b.eid), default=None)

    @staticmethod
    def approach(
        world: World, monster: Entity, meal: Entity, reach: int, events: list[BaseEvent]
    ) -> bool:
        """Take one step towards the body; False when the way is too long or blocked."""
        position = monster.position
        others = [e.position.point for e in (*world.party(), *world.monsters()) if e is not monster]
        path = PathFinder.path(
            world.game_map.walkable, position.point, meal.position.point, others
        )
        if not path or len(path) > reach * 2 or world.blocker_at(*path[0]) is not None:
            return False
        events.append(EntityMovedEvent(monster.eid, position.x, position.y))
        position.move_to(*path[0])
        return True
