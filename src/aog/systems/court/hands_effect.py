"""
Classes or Structs:
    HandsEffect: Lands the Grave Hands that hold their victim.

Purpose:
    This module punishes heroes who stop moving far away from the Queen.
    Dead hands hurt whoever stands in them and hold on.
    That gives a slow Queen the time to catch up.

Description:
    HandsEffect fills in the BaseQueenEffect Template Method.
    Defense softens the damage, and the grip is the grasped condition.
    The hands are not her own, so freezing her does not stop them.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.systems.court.base_queen_effect import BaseQueenEffect
from aog.systems.court.constants import HANDS_HOLD, HANDS_ZONE
from aog.systems.traits.incoming_hit_rules import IncomingHitRules


class HandsEffect(BaseQueenEffect):
    key = HANDS_ZONE
    title = "Grave Hands"
    by_hand = False
    magic = True

    def _power(self, queen: Entity, zone: GroundZone, victim: Entity) -> int:
        return IncomingHitRules.blow(zone.power, "", self._stats.derive(victim))

    def _after(self, victim: Entity, events: list[BaseEvent]) -> None:
        self._afflictions.apply_condition(victim, "grasped", HANDS_HOLD, events)
