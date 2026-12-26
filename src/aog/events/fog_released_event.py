"""
Classes or Structs:
    FogReleasedEvent: Frozen event sent when a Scroll of Fog fills the area around the player.

Purpose:
    This module defines the event sent when a Scroll of Fog fills the area around the player.
    A grey burst shows the fog billowing out.
    Subscribers react to it without the game rules knowing they exist.

Description:
    FogReleasedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as plain values so it can cross threads safely.
    It is collected by FogEffect and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent
from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class FogReleasedEvent(BaseEvent):
    eid: int
    tile: Point | None = None
