"""
Classes or Structs:
    LootDroppedEvent: Frozen event sent when a slain monster drops an item.

Purpose:
    This module defines the event sent when a slain monster drops an item.
    A golden sparkle tells the player that something fell to the floor.
    Subscribers react to it without the game rules knowing they exist.

Description:
    LootDroppedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries x and y as plain values so it can cross threads safely.
    It is collected by DeathSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class LootDroppedEvent(BaseEvent):
    x: int
    y: int
