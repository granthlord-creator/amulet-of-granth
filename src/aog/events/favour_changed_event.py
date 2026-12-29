"""
Classes or Structs:
    FavourChangedEvent: Frozen event sent when a god thinks better or worse of the hero.

Purpose:
    This module defines the event sent when Favour goes up or down.
    The screen shows the change, so players learn what their god likes.
    Subscribers react to it without the faith rules knowing they exist.

Description:
    FavourChangedEvent is a frozen slotted dataclass derived from BaseEvent.
    It carries the god's key and the change as plain values.
    It is collected by the faith rules and published on the EventBus by the game session.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class FavourChangedEvent(BaseEvent):
    god: str
    amount: int
