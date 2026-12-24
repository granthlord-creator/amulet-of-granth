"""
Classes or Structs:
    ShieldRules: Decides whether a monster's shield catches a blow.

Purpose:
    This module makes a shieldbearer a puzzle instead of a bag of health.
    Hits from the front do half damage, so the player walks around it or strikes unseen.
    Lingering damage such as poison and fire ignores the shield.

Description:
    ShieldRules is a stateless helper that melee, ranged and spell hits all ask.
    The shield only works while its bearer is aware and neither frozen nor afraid.
    The side it covers is the facing that ProtectorBehaviour keeps in the BrainComponent.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.directions import in_front
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import SHIELD_BLOCK_PCT

LOWERED: frozenset[str] = frozenset({"frozen", "fear"})


class ShieldRules:
    @staticmethod
    def covers(world: World, attacker: Entity, target: Entity) -> bool:
        if target.monster is None or not target.awareness.aware:
            return False
        if not world.content.monsters[target.monster.kind].shield:
            return False
        if LOWERED & target.status.buffs.keys():
            return False
        facing = target.monster.brain.facing
        return in_front(target.position.point, facing, attacker.position.point)

    @staticmethod
    def soften(
        world: World, attacker: Entity, target: Entity, amount: int, events: list[BaseEvent]
    ) -> int:
        """The damage that gets past the shield, at least one."""
        if not ShieldRules.covers(world, attacker, target):
            return amount
        events.append(StatusAppliedEvent(target.eid, "shielded", 0))
        return max(1, amount * (100 - SHIELD_BLOCK_PCT) // 100)
