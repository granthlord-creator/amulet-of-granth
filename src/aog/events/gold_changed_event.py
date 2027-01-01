"""
Classes or Structs:
    GoldChangedEvent: Frozen event sent when the hero's purse grows or shrinks.

Purpose:
    This module defines the event sent when gold is found, spent or stolen.
    The screen shows the change, because picking up gold needs no key press.
    Subscribers react to it without the rules knowing they exist.

Description:
    GoldChangedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries the change as a plain number, which is negative for a loss.
    It is collected by the trade rules and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class GoldChangedEvent(BaseEvent):
    amount: int
