"""
Classes or Structs:
    ItemBoughtEvent: Frozen event sent when a merchant hands over an item.

Purpose:
    This module defines the event sent when the hero buys something for the bag.
    The sound of a purchase follows the kind of the item.
    Subscribers react to it without the rules knowing they exist.

Description:
    ItemBoughtEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries the item's key as a plain value.
    It is collected by the TradeSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ItemBoughtEvent(BaseEvent):
    item_key: str
