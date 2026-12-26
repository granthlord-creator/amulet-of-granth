"""
Classes or Structs:
    CallerBehaviour: Lets a monster wake its neighbours after a short warning.

Purpose:
    This module makes hunting dogs dangerous to more than your ankles.
    A dog that sees the player draws breath first and barks on its next turn.
    Killing, stunning, freezing or frightening it in between keeps the others asleep.

Description:
    CallerBehaviour is a Strategy that stores the start of the call in the BrainComponent.
    World time moves once per player action, so the player always gets one action to respond.
    One call is enough for a pack, so other callers in earshot count as having called too.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import CALL_RANGE
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.monster_called_event import MonsterCalledEvent
from aog.events.monster_calling_event import MonsterCallingEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent


class CallerBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        brain = monster.monster.brain
        if brain.calling_since is not None:
            if world.time > brain.calling_since:
                self._call(world, monster, events)
            return True
        if brain.called or not world.is_visible(*monster.position.point):
            return False
        near = self._in_earshot(world, monster)
        if any(m.monster is not None and m.monster.brain.is_calling for m in near):
            return False
        if all(m.awareness.aware for m in near):
            return False
        brain.calling_since = world.time
        monster.awareness.last_seen = world.player.position.point
        events.append(MonsterCallingEvent(monster.eid))
        world.log(f"The {monster.name} is about to {self._voice(world, monster)}!")
        return True

    def _call(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        assert monster.monster is not None
        monster.monster.brain.interrupt()
        seen = monster.awareness.last_seen or world.player.position.point
        for other in self._in_earshot(world, monster):
            assert other.monster is not None
            other.monster.brain.called = True
            if not other.awareness.aware:
                other.awareness.notice(seen)
                events.append(MonsterNoticedEvent(other.eid))
        events.append(MonsterCalledEvent(monster.eid))
        voice = self._voice(world, monster)
        world.log(f"The {monster.name} {voice}s! Something nearby heard it.")

    @staticmethod
    def _voice(world: World, monster: Entity) -> str:
        assert monster.monster is not None
        return world.content.monsters[monster.monster.kind].call

    @staticmethod
    def _in_earshot(world: World, monster: Entity) -> list[Entity]:
        return [
            m
            for m in world.monsters()
            if m is not monster and m.position.distance_to(monster.position) <= CALL_RANGE
        ]
