"""
Classes or Structs:
    StatusAppliedEvent: Frozen event sent when a status such as poison, bleeding or a potion buff is
        applied.

Purpose:
    This module defines the event sent when a status such as poison, bleeding or a potion buff is
    applied.
    A short label over the entity names the new status.
    Subscribers react to it without the game rules knowing they exist.

Description:
    StatusAppliedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid, status and amount as plain values so it can cross threads safely.
    It is collected by the combat and item rules and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class StatusAppliedEvent(BaseEvent):
    eid: int
    status: str
    amount: int
