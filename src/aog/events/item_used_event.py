"""
Classes or Structs:
    ItemUsedEvent: Frozen event sent when the player reads a scroll or drinks a potion.

Purpose:
    This module defines the event sent when the player reads a scroll or drinks a potion.
    The feedback layer shows a puff in the item's colour and its true name.
    Subscribers react to it without the game rules knowing they exist.

Description:
    ItemUsedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and item_key as plain values so it can cross threads safely.
    It is collected by ItemUseSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ItemUsedEvent(BaseEvent):
    eid: int
    item_key: str
