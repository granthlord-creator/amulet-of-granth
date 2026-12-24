"""
Classes or Structs:
    HelperBehaviour: Drums for its friends, who move faster while the beat lasts.

Purpose:
    This module makes a drummer the first target of an orc warband.
    Its friends speed up until it is killed, stunned, frozen or frightened.
    The drum is loud as well, so a long fight wakes sleepers around it.

Description:
    HelperBehaviour is a Strategy that remembers in the BrainComponent whether it is drumming.
    The first action only raises the sticks, which gives the player a moment to respond.
    Without friends in earshot it leaves the action to the chase and fights like anyone else.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import DRUM_RANGE, MAX_RETREATS
from aog.ai.flee_ai import FleeAi
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.monster_drummed_event import MonsterDrummedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import MONSTER_BUFFS
from aog.systems.noise_system import NoiseSystem


class HelperBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        brain, position = monster.monster.brain, monster.position
        friends = self._friends(world, monster)
        if not friends or not world.is_visible(*position.point):
            brain.drumming = False
            return False
        monster.awareness.last_seen = world.player.position.point
        distance = position.distance_to(world.player.position)
        too_close = distance <= world.content.monsters[monster.monster.kind].retreat_range
        may_retreat = not brain.backed_off and brain.retreats < MAX_RETREATS
        if too_close and may_retreat and FleeAi.try_flee(world, monster, events):
            brain.backed_off = True
            brain.retreats += 1
            return True
        brain.backed_off = False
        if distance <= 1:
            return False
        if not brain.drumming:
            brain.drumming = True
            events.append(StatusAppliedEvent(monster.eid, "drumming", 0))
            world.log(f"The {monster.name} raises its sticks!")
            return True
        for friend in friends:
            friend.status.buffs["drummed"] = MONSTER_BUFFS["drummed"].turns
        events.append(MonsterDrummedEvent(monster.eid))
        NoiseSystem.ring(world, position.point, events)
        return True

    @staticmethod
    def _friends(world: World, monster: Entity) -> list[Entity]:
        return [
            m
            for m in world.monsters()
            if m is not monster
            and m.awareness.aware
            and m.position.distance_to(monster.position) <= DRUM_RANGE
        ]
