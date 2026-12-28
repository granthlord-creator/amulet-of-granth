"""
Classes or Structs:
    TimeRewoundEvent: Frozen event sent when the player spends a Sand of Time to undo a turn.

Purpose:
    This module defines the event sent when the player spends a Sand of Time to undo a turn.
    The rewind effect, a banner and revival sparks for monsters brought back are driven by it.
    Subscribers react to it without the game rules knowing they exist.

Description:
    TimeRewoundEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries floor_changed, floor, revived and echo_turns as plain values so it can cross threads safely.
    It is collected by GameSession and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class TimeRewoundEvent(BaseEvent):
    floor_changed: bool
    floor: int
    revived: tuple[int, ...]
    echo_turns: int = 0
    promise: str = ""
