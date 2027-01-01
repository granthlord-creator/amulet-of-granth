"""
Classes or Structs:
    TimeSandBoughtEvent: Frozen event sent when the hero buys a Time Sand.

Purpose:
    This module defines the event sent when a merchant sells a Time Sand.
    The Sands belong to the timeline and not to the world, so the timeline has to hear of it.
    No rewind goes past this moment, or a bought Sand could take its own price back.

Description:
    TimeSandBoughtEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries nothing, because a shop sells only one Sand at a time.
    It is collected by the TradeSystem and read by the Timeline before anyone else.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class TimeSandBoughtEvent(BaseEvent):
    """A Time Sand changed hands."""
