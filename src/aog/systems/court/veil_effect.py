"""
Classes or Structs:
    VeilEffect: Lands the Lifted Veil on everyone who sees her face.

Purpose:
    This module makes heroes look for cover.
    Whoever can see the Queen when her veil is up is hurt and slowed.
    Pillars are the answer, and Defense is not.

Description:
    VeilEffect fills in the BaseQueenEffect Template Method.
    The zone already holds every tile that she can see, because she stands still.
    The damage is flat, so it hurts heavy and light heroes alike.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.systems.court.base_queen_effect import BaseQueenEffect
from aog.systems.court.constants import VEIL_SLOW, VEIL_ZONE


class VeilEffect(BaseQueenEffect):
    key = VEIL_ZONE
    title = "Lifted Veil"
    magic = True

    def _power(self, queen: Entity, zone: GroundZone, victim: Entity) -> int:
        return zone.power

    def _after(self, victim: Entity, events: list[BaseEvent]) -> None:
        self._afflictions.apply_condition(victim, "slowed", VEIL_SLOW, events)
