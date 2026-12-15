"""
Classes or Structs:
    PlayerWaitedEvent: Frozen event sent when the player spends a turn waiting.

Purpose:
    This module defines the event sent when the player spends a turn waiting.
    It lets listeners know a turn passed without any movement.
    Subscribers react to it without the game rules knowing they exist.

Description:
    PlayerWaitedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries eid as plain values so it can cross threads safely.
    It is collected by WaitCommand and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class PlayerWaitedEvent(BaseEvent):
    eid: int
