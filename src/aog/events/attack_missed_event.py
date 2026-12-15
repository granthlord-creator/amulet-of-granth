"""
Classes or Structs:
    AttackMissedEvent: Frozen event sent when the player dodges a monster's attack.

Purpose:
    This module defines the event sent when the player dodges a monster's attack.
    The feedback layer shows a dodge label over the defender.
    Subscribers react to it without the game rules knowing they exist.

Description:
    AttackMissedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries attacker and defender as plain values so it can cross threads safely.
    It is collected by CombatSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class AttackMissedEvent(BaseEvent):
    attacker: int
    defender: int
