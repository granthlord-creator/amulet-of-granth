"""
Classes or Structs:
    SweepEffect: Lands the Burial Sweep around the Queen.

Purpose:
    This module punishes heroes who stay next to the Queen.
    The torn train of her dress hits every tile around her.
    Stepping away in time avoids all of it.

Description:
    SweepEffect fills in the BaseQueenEffect Template Method.
    Its power is a share of her attack, and Defense softens it like a blow.
    Dodge and shields are never asked.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.systems.court.base_queen_effect import BaseQueenEffect
from aog.systems.court.constants import SWEEP_ZONE
from aog.systems.traits.incoming_hit_rules import IncomingHitRules


class SweepEffect(BaseQueenEffect):
    key = SWEEP_ZONE
    title = "Burial Sweep"

    def _power(self, queen: Entity, zone: GroundZone, victim: Entity) -> int:
        raw = queen.combat.base_attack * zone.power // 100
        return IncomingHitRules.blow(raw, "", self._stats.derive(victim))
