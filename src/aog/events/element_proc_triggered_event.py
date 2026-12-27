"""
Classes or Structs:
    ElementProcTriggeredEvent: Frozen event sent when a weapon element such as Frost or Storm
        triggers on a hit.

Purpose:
    This module defines the event sent when a weapon element such as Frost or Storm triggers on a
    hit.
    Coloured particles show which element fired.
    Subscribers react to it without the game rules knowing they exist.

Description:
    ElementProcTriggeredEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid and element as plain values so it can cross threads safely.
    It is collected by CombatSystem and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class ElementProcTriggeredEvent(BaseEvent):
    eid: int
    element: str
