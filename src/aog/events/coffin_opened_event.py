"""
Classes or Structs:
    CoffinOpenedEvent: Somebody pushed the lid off a coffin.

Purpose:
    This module announces that a coffin now stands open.
    Opening one costs a turn, so the player should hear and see that it worked.
    Rules publish it without knowing who shows it.

Description:
    CoffinOpenedEvent is a frozen dataclass that carries the tile of the coffin.
    Feedback for sound and particles observes it through the EventBus.
    It holds plain numbers only, so it is safe to pass between threads.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class CoffinOpenedEvent(BaseEvent):
    x: int
    y: int
