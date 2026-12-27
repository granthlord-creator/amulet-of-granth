"""
Classes or Structs:
    ItemDestroyedEvent: Frozen event sent when the player destroys an item from the bag.

Purpose:
    This module defines the event sent when the player destroys an item for good.
    The sound feedback plays the item breaking.
    Subscribers react to it without the game rules knowing they exist.

Description:
    ItemDestroyedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and item_key as plain values so it can cross threads safely.
    It is collected by DestroyItemCommand and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ItemDestroyedEvent(BaseEvent):
    eid: int
    item_key: str
