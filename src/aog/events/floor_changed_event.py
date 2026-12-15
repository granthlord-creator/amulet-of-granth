"""
Classes or Structs:
    FloorChangedEvent: Frozen event sent when the player takes the stairs to another floor.

Purpose:
    This module defines the event sent when the player takes the stairs to another floor.
    The timeline refills the Sands of Time on a first visit and the interface shows a banner.
    Subscribers react to it without the game rules knowing they exist.

Description:
    FloorChangedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries floor and first_visit as plain values so it can cross threads safely.
    It is collected by TakeStairsCommand and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class FloorChangedEvent(BaseEvent):
    floor: int
    first_visit: bool
