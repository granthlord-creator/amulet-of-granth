"""
Classes or Structs:
    ProjectileImpactedEvent: Says where a projectile struck a creature or came to rest.

Purpose:
    This module lets feedback show sparks, flames or frost where a shot lands.
    A target id of minus one means the projectile hit a wall or ran out of range.
    The colour travels with the event so effects match the missile that was seen.

Description:
    ProjectileImpactedEvent is a frozen dataclass collected by ProjectileSystem.
    One event is sent per creature hit and one when the projectile stops.
    Observers subscribe through the EventBus and never touch the world.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class ProjectileImpactedEvent(BaseEvent):
    pid: int
    payload_key: str
    x: int
    y: int
    target_eid: int
    color: Color
    spell: str = ""
