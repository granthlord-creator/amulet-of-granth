"""
Classes or Structs:
    BaseEvent: Frozen dataclass that every game and interface event derives from.

Purpose:
    This module defines the common parent of all events sent over the event bus.
    It lets the bus accept any event while subscribers still receive concrete types.
    It keeps events immutable so they are safe to pass between threads.

Description:
    BaseEvent is an empty frozen dataclass with slots.
    Concrete events subclass it, add their own fields and use past-tense names.
    The EventBus dispatches on the exact class of each published event.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BaseEvent:
    """Parent class of every event."""
