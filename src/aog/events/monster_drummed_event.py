"""
Classes or Structs:
    MonsterDrummedEvent: Frozen event sent for every beat of a war drum.

Purpose:
    This module defines the event sent for every beat of a war drum.
    The player hears and sees where the drum is, so it can be silenced.
    Subscribers react to it without the game rules knowing they exist.

Description:
    MonsterDrummedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as a plain value so it can cross threads safely.
    HelperBehaviour adds it to the turn's events, which the game session publishes.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class MonsterDrummedEvent(BaseEvent):
    eid: int
