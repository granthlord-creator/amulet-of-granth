"""
Classes or Structs:
    EntityHealedEvent: Frozen event sent when an entity regains health from a potion, lifesteal or
        an ability.

Purpose:
    This module defines the event sent when an entity regains health from a potion, lifesteal or an
    ability.
    Green particles and a number show how much was healed.
    Subscribers react to it without the game rules knowing they exist.

Description:
    EntityHealedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and amount as plain values so it can cross threads safely.
    It is collected by the healing rules and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class EntityHealedEvent(BaseEvent):
    eid: int
    amount: int
