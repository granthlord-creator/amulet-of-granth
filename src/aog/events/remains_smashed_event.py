"""
Classes or Structs:
    RemainsSmashedEvent: A body on the ground was destroyed for good.

Purpose:
    This module announces that a body can no longer rise.
    Breaking one is a real choice, so it deserves its own sound and splinters.
    Rules publish it without knowing who shows it.

Description:
    RemainsSmashedEvent is a frozen dataclass that carries the tile of the body.
    Feedback for sound and particles observes it through the EventBus.
    It holds plain numbers only, so it is safe to pass between threads.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class RemainsSmashedEvent(BaseEvent):
    x: int
    y: int
