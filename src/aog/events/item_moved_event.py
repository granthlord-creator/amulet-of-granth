"""
Classes or Structs:
    ItemMovedEvent: Frozen event sent when an item changes place in the bag or on the body.

Purpose:
    This module defines the event sent when an item changes place in the bag or on the body.
    The sound feedback plays the item being set down in its new place.
    Subscribers react to it without the game rules knowing they exist.

Description:
    ItemMovedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and item_key as plain values so it can cross threads safely.
    It is collected by the free move and swap commands and published by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ItemMovedEvent(BaseEvent):
    eid: int
    item_key: str
