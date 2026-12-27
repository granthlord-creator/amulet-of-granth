"""
Classes or Structs:
    GearEnchantedEvent: Frozen event sent when a scroll enchants a weapon or armour.

Purpose:
    This module defines the event sent when a scroll enchants a weapon or armour.
    The enchantment is either the word plus or an element key used for the colour.
    Subscribers react to it without the game rules knowing they exist.

Description:
    GearEnchantedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and enchantment as plain values so it can cross threads safely.
    It is collected by the enchant effects and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class GearEnchantedEvent(BaseEvent):
    eid: int
    enchantment: str
