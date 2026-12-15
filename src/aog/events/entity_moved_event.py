"""
Classes or Structs:
    EntityMovedEvent: Frozen event sent when an entity steps onto a new tile.

Purpose:
    This module defines the event sent when an entity steps onto a new tile.
    Renderers use the old position to slide the sprite smoothly.
    Subscribers react to it without the game rules knowing they exist.

Description:
    EntityMovedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid, from_x and from_y as plain values so it can cross threads safely.
    It is collected by the movement rules and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class EntityMovedEvent(BaseEvent):
    eid: int
    from_x: int
    from_y: int
