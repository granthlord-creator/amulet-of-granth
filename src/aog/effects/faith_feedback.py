"""
Classes or Structs:
    FaithFeedback: Shows how a god feels about what the hero just did.

Purpose:
    This module makes a change of Favour visible the moment it happens.
    Players learn their god's taste by seeing it, not by reading a table.
    Praise and anger look different at a glance.

Description:
    FaithFeedback is an Observer of FavourChangedEvent on the EventBus.
    Gains float up in the god's color, and losses in red.
    It runs on the main thread and only touches the effects layer.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import MAGIC
from aog.events.favour_changed_event import FavourChangedEvent
from aog.rendering.constants import RED

RISE = 52


class FaithFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [bus.subscribe(FavourChangedEvent, self.on_favour)]

    def on_favour(self, event: FavourChangedEvent) -> None:
        source = self._c.source
        god = source.rules.content.gods[event.god]
        cx, cy = self._c.center(source.world.hero.eid)
        color = god.color if event.amount > 0 else RED
        self._c.effects.text(cx, cy - RISE, f"{event.amount:+d} Favour", color, 24, 1.6)
        self._c.effects.burst(cx, cy, color, 14, 120, size=2, life=0.6, style=MAGIC)
