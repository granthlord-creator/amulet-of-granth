"""
Classes or Structs:
    InventoryChangedEvent: Frozen event sent when the bag is rearranged by a free action.

Purpose:
    This module defines the event sent when the bag is rearranged by a free action.
    The inventory screen redraws when it sees this event.
    Subscribers react to it without the game rules knowing they exist.

Description:
    InventoryChangedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries no fields because the event itself is the whole message.
    It is collected by the free bag commands and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class InventoryChangedEvent(BaseEvent):
    """No data: the event itself is the message."""
