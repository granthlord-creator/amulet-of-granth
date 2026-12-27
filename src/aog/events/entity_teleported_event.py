"""
Classes or Structs:
    EntityTeleportedEvent: Frozen event sent when an entity is moved instantly by teleportation or
        blink.

Purpose:
    This module defines the event sent when an entity is moved instantly by teleportation or blink.
    The feedback layer bursts at both ends and snaps the sprite to its new tile.
    Subscribers react to it without the game rules knowing they exist.

Description:
    EntityTeleportedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid, from_x and from_y as plain values so it can cross threads safely.
    It is collected by the teleport and blink effects and published on the EventBus by the game
    session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class EntityTeleportedEvent(BaseEvent):
    eid: int
    from_x: int
    from_y: int
