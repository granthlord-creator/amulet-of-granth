"""
Classes or Structs:
    CowardBehaviour: Makes a badly hurt monster run for help, once.

Purpose:
    This module makes goblins and rats value their own lives.
    A hurt coward runs to friends who have not noticed the player and brings them back.
    It only runs once, so after that it fights to the end.

Description:
    CowardBehaviour is a Strategy that counts its flight down in the monster's BrainComponent.
    It heads for an unaware friend who is closer to it than to the player, or simply away.
    A monster with brave_pack in its template stands its ground among enough of its own kind.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import (
    FLEE_HEALTH_PCT,
    FLEE_TURNS,
    FRIEND_GROUP_RANGE,
    FRIEND_RANGE,
    MAX_FRIENDS,
    PACK_RANGE,
)
from aog.ai.flee_ai import FleeAi
from aog.ai.path_finder import PathFinder
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.faith.silence_rules import SilenceRules


class CowardBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        brain = monster.monster.brain
        if brain.flee_turns <= 0:
            if brain.fled or not self._is_hurt(monster) or self._is_brave(world, monster):
                return False
            brain.fled, brain.flee_turns = True, FLEE_TURNS
            events.append(StatusAppliedEvent(monster.eid, "fleeing", FLEE_TURNS))
            if world.spotted(monster):
                world.log(f"The {monster.name} runs for its life!")
        if world.is_visible(*monster.position.point):
            monster.awareness.last_seen = world.player.position.point
        brain.flee_turns -= 1
        friend = self._friend(world, monster)
        if friend is not None and monster.position.distance_to(friend.position) <= 1:
            self._rally(world, monster, friend, events)
            brain.flee_turns = 0
            return True
        if friend is not None and self._step_to(world, monster, friend, events):
            return True
        if FleeAi.try_flee(world, monster, events):
            return True
        brain.flee_turns = 0
        return False

    @staticmethod
    def _is_hurt(monster: Entity) -> bool:
        health = monster.health
        return health.hp * 100 <= health.base_max_hp * FLEE_HEALTH_PCT

    @staticmethod
    def _is_brave(world: World, monster: Entity) -> bool:
        assert monster.monster is not None
        kind = monster.monster.kind
        needed = world.content.monsters[kind].brave_pack
        if not needed:
            return False
        near = (
            m for m in world.monsters() if m.position.distance_to(monster.position) <= PACK_RANGE
        )
        return sum(m.monster is not None and m.monster.kind == kind for m in near) >= needed

    @staticmethod
    def _unaware(world: World) -> list[Entity]:
        return [m for m in world.monsters() if not m.awareness.aware]

    def _friend(self, world: World, monster: Entity) -> Entity | None:
        """The nearest helper that can be reached without running past the player."""
        player = world.player.position
        steps = {m.eid: m.position.distance_to(monster.position) for m in self._unaware(world)}
        helpers = [
            m
            for m in self._unaware(world)
            if steps[m.eid] <= FRIEND_RANGE and steps[m.eid] < m.position.distance_to(player)
        ]
        return min(helpers, key=lambda m: (steps[m.eid], m.eid), default=None)

    @staticmethod
    def _step_to(world: World, monster: Entity, friend: Entity, events: list[BaseEvent]) -> bool:
        blocked = [e.position.point for e in (world.player, *world.monsters())]
        blocked = [p for p in blocked if p not in (monster.position.point, friend.position.point)]
        position = monster.position
        path = PathFinder.path(
            world.game_map.walkable, position.point, friend.position.point, blocked
        )
        if not path or len(path) > FRIEND_RANGE * 2 or world.blocker_at(*path[0]) is not None:
            return False
        events.append(EntityMovedEvent(monster.eid, position.x, position.y))
        position.move_to(*path[0])
        return True

    def _rally(
        self, world: World, monster: Entity, friend: Entity, events: list[BaseEvent]
    ) -> None:
        if SilenceRules.muted(world, monster.position.point):
            return
        seen = monster.awareness.last_seen or world.player.position.point
        group = [
            m
            for m in self._unaware(world)
            if m.position.distance_to(friend.position) <= FRIEND_GROUP_RANGE
        ]
        group.sort(key=lambda m: (m.position.distance_to(friend.position), m.eid))
        for helper in group[:MAX_FRIENDS]:
            helper.awareness.notice(seen)
            events.append(MonsterNoticedEvent(helper.eid))
        world.log("Something is calling for help!")
