"""
Classes or Structs:
    TollerBehaviour: Strategy for a priest that wakes the dead with a handbell.

Purpose:
    This module gives the Bone Priest its bell, which is the heart of the Crypts.
    The bell is raised one action before it rings, so the player can always answer.
    Killing or stopping the priest, or smashing the bodies, keeps the dead down.

Description:
    TollerBehaviour is a Strategy that needs a body in its line of sight to start.
    The raised bell is stored in the BrainComponent, so stuns, freezes and fear lower it again.
    RemainsRules stands the bodies up, and the ringing also wakes sleepers nearby.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import (
    SHOOTER_HOLD_RANGE,
    TOLL_COOLDOWN,
    TOLL_KEY,
    TOLL_RANGE,
)
from aog.ai.behaviours.retreat_step import RetreatStep
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.monster_tolled_event import MonsterTolledEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.cold_wave.cold_wave_caster import ColdWaveCaster
from aog.systems.noise_system import NoiseSystem
from aog.systems.remains.remains_rules import RemainsRules
from aog.world.line_of_fire import LineOfFire


class TollerBehaviour(BaseBehaviour):
    def __init__(self, remains: RemainsRules, cold: ColdWaveCaster) -> None:
        self._remains = remains
        self._cold = cold

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        brain = monster.monster.brain
        if not world.spotted(monster):
            brain.ringing = False
            return False
        monster.awareness.last_seen = world.player.position.point
        bodies = self._bodies(world, monster)
        if brain.ringing:
            brain.ringing = False
            self._ring(world, monster, bodies, events)
            return True
        if bodies and TOLL_KEY not in monster.status.buffs:
            brain.ringing = True
            events.append(StatusAppliedEvent(monster.eid, "bell_raised", 0))
            world.log(f"The {monster.name} raises its bell!", heard=True)
            return True
        if self._cold.try_cast(world, monster, events):
            return True
        if RetreatStep.try_step(world, monster, events):
            return True
        return 1 < monster.position.distance_to(world.player.position) <= SHOOTER_HOLD_RANGE

    def _ring(
        self, world: World, monster: Entity, bodies: list[Entity], events: list[BaseEvent]
    ) -> None:
        monster.status.buffs[TOLL_KEY] = TOLL_COOLDOWN
        events.append(MonsterTolledEvent(monster.eid))
        risen = [body for body in bodies if self._remains.raise_body(world, body, events)]
        world.log("The bell rings. The dead stand up!" if risen else "The bell rings.", heard=True)
        NoiseSystem.ring(world, monster.position.point, events)

    @staticmethod
    def _bodies(world: World, monster: Entity) -> list[Entity]:
        here = monster.position.point
        return [
            body
            for body in world.remains()
            if body.position.point == here
            or LineOfFire.clear_shot(world.game_map, here, body.position.point, TOLL_RANGE)
        ]
