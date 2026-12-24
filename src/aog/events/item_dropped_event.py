"""
Classes or Structs:
    ItemDroppedEvent: Frozen event sent when the player puts an item down on the floor.

Purpose:
    This module defines the event sent when the player puts an item down on the floor.
    The sound feedback plays the item landing on the stone.
    Subscribers react to it without the game rules knowing they exist.

Description:
    ItemDroppedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and item_key as plain values so it can cross threads safely.
    It is collected by the two drop commands and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ItemDroppedEvent(BaseEvent):
    eid: int
    item_key: str
