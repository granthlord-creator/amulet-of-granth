"""
Classes or Structs:
    ShooterBehaviour: Keeps archers and casters at a distance.

Purpose:
    This module stops archers and casters from walking into sword range.
    They back away from a close player, but only every second action, so they can be caught.
    A cornered shooter fights, and nobody can be led around a pillar forever.

Description:
    ShooterBehaviour is a Strategy that alternates one step back with one attempt to shoot.
    The template's retreat_range says how close is too close, and zero means it never retreats.
    Within SHOOTER_HOLD_RANGE it waits for its next shot instead of coming closer.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import MAX_RETREATS, SHOOTER_HOLD_RANGE
from aog.ai.flee_ai import FleeAi
from aog.ai.monster_caster_protocol import MonsterCasterProtocol
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class ShooterBehaviour(BaseBehaviour):
    def __init__(self, caster: MonsterCasterProtocol) -> None:
        self._caster = caster

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        position, brain = monster.position, monster.monster.brain
        if not world.is_visible(*position.point):
            brain.backed_off = False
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
        if distance <= 1 or distance > SHOOTER_HOLD_RANGE:
            return False  # The chase bites back up close, and shoots or approaches from afar.
        self._caster.try_cast(world, monster, events)
        return True
