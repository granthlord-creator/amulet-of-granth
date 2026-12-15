"""
Classes or Structs:
    ItemUnequippedEvent: Frozen event sent when the player takes off or drops a worn item.

Purpose:
    This module defines the event sent when the player takes off or drops a worn item.
    Listeners may refresh the character sprite and the sheet.
    Subscribers react to it without the game rules knowing they exist.

Description:
    ItemUnequippedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and item_key as plain values so it can cross threads safely.
    It is collected by the unequip and drop commands and published on the EventBus by the game
    session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ItemUnequippedEvent(BaseEvent):
    eid: int
    item_key: str
