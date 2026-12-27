"""
Classes or Structs:
    BaseZoneEffect: Abstract Strategy for what a lingering ground effect does each turn.

Purpose:
    This module separates the bookkeeping of ground zones from what they actually do.
    Grasping hands slow and hurt, burning ground scorches and a frost field chills.
    Spells and other systems register their own zone effects under unique keys.

Description:
    BaseZoneEffect is a Strategy whose on_tick runs once per turn for each victim in the zone.
    The optional on_expire hook runs when the zone runs out of turns.
    ZoneSystem decides who counts as a victim, so effects only describe their result.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World


class BaseZoneEffect(ABC):
    key: str = ""

    @abstractmethod
    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """Affect one creature standing in the zone for one turn."""

    def on_turn(self, world: World, zone: GroundZone) -> None:
        """Called after each turn has been counted, when a zone may still get more time."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        """Called once when the zone runs out of turns."""
