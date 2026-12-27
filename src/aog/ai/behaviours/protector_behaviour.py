"""
Classes or Structs:
    ProtectorBehaviour: Puts a shield between the player and the friends behind it.

Purpose:
    This module makes shieldbearers guard archers and drummers instead of just charging.
    The player has to walk around them or deal with their friends first.
    Up close the shield turns slowly, which rewards every step around it.

Description:
    ProtectorBehaviour is a Strategy that keeps its facing in the monster's BrainComponent.
    From afar it always faces the player, but next to the player it needs a few actions to turn.
    Its post is the tile in front of the nearest friend worth guarding, found with PathFinder.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import GUARD_RANGE, TURN_ACTIONS
from aog.ai.path_finder import PathFinder
from aog.content.constants import HELPER, MENDER, SHOOTER, TOLLER
from aog.core.base_event import BaseEvent
from aog.core.directions import in_front, toward
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent

WORTH_GUARDING = frozenset({SHOOTER, HELPER, MENDER, TOLLER})


class ProtectorBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        if not world.is_visible(*monster.position.point):
            return False
        self._turn(world, monster)
        monster.awareness.last_seen = world.player.position.point
        if monster.position.distance_to(world.player.position) <= 1:
            return False
        post = self._post(world, monster)
        if post is None:
            return False
        if post == monster.position.point:
            return True
        return self._step_to(world, monster, post, events)

    @staticmethod
    def _turn(world: World, monster: Entity) -> None:
        assert monster.monster is not None
        brain, here = monster.monster.brain, monster.position.point
        hero = world.player.position.point
        close = monster.position.distance_to(world.player.position) <= 1
        if close and brain.facing != (0, 0) and not in_front(here, brain.facing, hero):
            brain.flanked += 1
            if brain.flanked < TURN_ACTIONS:
                return
        brain.flanked = 0
        brain.facing = toward(here, hero)

    @staticmethod
    def _post(world: World, monster: Entity) -> Point | None:
        """The tile between the nearest friend worth guarding and the player."""
        friends = [
            m
            for m in world.monsters()
            if m is not monster
            and m.monster is not None
            and m.awareness.aware
            and WORTH_GUARDING & set(world.content.monsters[m.monster.kind].behaviours)
            and m.position.distance_to(monster.position) <= GUARD_RANGE
        ]
        if not friends:
            return None
        friend = min(friends, key=lambda m: (m.position.distance_to(monster.position), m.eid))
        x, y = friend.position.point
        dx, dy = toward((x, y), world.player.position.point)
        post = (x + dx, y + dy)
        if not world.game_map.in_bounds(*post) or not world.game_map.walkable[post]:
            return None
        blocker = world.blocker_at(*post)
        return post if blocker is None or blocker is monster else None

    @staticmethod
    def _step_to(world: World, monster: Entity, post: Point, events: list[BaseEvent]) -> bool:
        position = monster.position
        blocked = [e.position.point for e in (*world.party(), *world.monsters())]
        blocked = [p for p in blocked if p != position.point]
        path = PathFinder.path(world.game_map.walkable, position.point, post, blocked)
        if not path or len(path) > GUARD_RANGE * 2:
            return False
        events.append(EntityMovedEvent(monster.eid, position.x, position.y))
        position.move_to(*path[0])
        return True
