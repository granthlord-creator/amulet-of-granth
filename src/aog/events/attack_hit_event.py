"""
Classes or Structs:
    AttackHitEvent: Frozen event sent when an attack lands on its target.

Purpose:
    This module defines the event sent when an attack lands on its target.
    Hit-stop, screen shake, blood and damage numbers are all driven by it.
    Subscribers react to it without the game rules knowing they exist.

Description:
    AttackHitEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries attacker, defender, damage, crit and elemental as plain values so it can cross
    threads safely.
    It is collected by CombatSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class AttackHitEvent(BaseEvent):
    attacker: int
    defender: int
    damage: int
    crit: bool
    elemental: int
    backstab: bool = False
