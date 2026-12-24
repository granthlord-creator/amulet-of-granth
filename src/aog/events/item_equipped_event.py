"""
Classes or Structs:
    ItemEquippedEvent: Frozen event sent when the player puts on a piece of gear.

Purpose:
    This module defines the event sent when the player puts on a piece of gear.
    The feedback layer celebrates the new item with a golden burst.
    Subscribers react to it without the game rules knowing they exist.

Description:
    ItemEquippedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and item_key as plain values so it can cross threads safely.
    It is collected by EquipCommand and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ItemEquippedEvent(BaseEvent):
    eid: int
    item_key: str
