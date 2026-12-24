"""
Classes or Structs:
    MonsterCallingEvent: Frozen event sent when a monster starts a call that will wake others.

Purpose:
    This module defines the event sent when a monster starts a call that will wake others.
    The player gets one action to stop it.
    Subscribers react to it without the game rules knowing they exist.

Description:
    MonsterCallingEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as a plain value so it can cross threads safely.
    CallerBehaviour adds it to the turn's events, which the game session publishes.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class MonsterCallingEvent(BaseEvent):
    eid: int
