"""
Classes or Structs:
    DamageTickedEvent: Frozen event sent when poison, bleeding or thorns deal damage outside a
        normal attack.

Purpose:
    This module defines the event sent when poison, bleeding or thorns deal damage outside a normal
    attack.
    Small coloured numbers show the damage and its source.
    Subscribers react to it without the game rules knowing they exist.

Description:
    DamageTickedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid, amount and source as plain values so it can cross threads safely.
    It is collected by StatusSystem and CombatSystem and published on the EventBus by the game
    session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class DamageTickedEvent(BaseEvent):
    eid: int
    amount: int
    source: str
