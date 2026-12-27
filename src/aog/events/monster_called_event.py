"""
Classes or Structs:
    MonsterCalledEvent: Frozen event sent when a monster has called and woken its neighbours.

Purpose:
    This module defines the event sent when a monster has called and woken its neighbours.
    The interface shows and plays the bark.
    Subscribers react to it without the game rules knowing they exist.

Description:
    MonsterCalledEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as a plain value so it can cross threads safely.
    CallerBehaviour adds it to the turn's events, which the game session publishes.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class MonsterCalledEvent(BaseEvent):
    eid: int
