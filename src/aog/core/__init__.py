"""
Classes or Structs:
    None

Purpose:
    This package collects the small shared building blocks of the game.
    It gives every other package one place to import events, keys and shared types from.
    It sits at the bottom of the dependency tree so it never imports game systems.

Description:
    The module re-exports the event bus, the base event and the item key helper.
    Shared type aliases for points and colours are re-exported as well.
    Callers write from aog.core import EventBus instead of reaching into submodules.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.event_bus import EventBus, Subscription
from aog.core.item_key import ItemKey
from aog.core.types import Color, Point

__all__ = ["BaseEvent", "Color", "EventBus", "ItemKey", "Point", "Subscription"]
