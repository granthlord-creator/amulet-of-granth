"""
Classes or Structs:
    ProjectileLaunchedEvent: Says that an arrow, bolt or spell has just been fired.

Purpose:
    This module lets sound and visual feedback react to a shot leaving its shooter.
    The projectile itself is drawn from the world each frame, so this only marks the moment.
    A twang or a whoosh makes a monster's shot noticeable before it arrives.

Description:
    ProjectileLaunchedEvent is a frozen dataclass collected by ProjectileSystem.
    It names the projectile id, the payload key, the shooter and the starting tile.
    The GameSession publishes it on the EventBus after the command finishes.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ProjectileLaunchedEvent(BaseEvent):
    pid: int
    payload_key: str
    owner_eid: int
    x: int
    y: int
    spell: str = ""
