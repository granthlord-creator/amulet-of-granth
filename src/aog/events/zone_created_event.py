"""
Classes or Structs:
    ZoneCreatedEvent: Says that a lingering area effect has appeared on the ground.

Purpose:
    This module lets feedback flash the tiles of a new area effect.
    The zone itself is drawn from the world every frame for as long as it lasts.
    The event only marks the moment it appeared, for particles and sound.

Description:
    ZoneCreatedEvent is a frozen dataclass collected by ZoneSystem.
    It carries the zone id, effect key, colour and covered tiles.
    The GameSession publishes it on the EventBus once the command finishes.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Color, Point


@dataclass(frozen=True, slots=True)
class ZoneCreatedEvent(BaseEvent):
    zid: int
    effect_key: str
    color: Color
    tiles: tuple[Point, ...]
