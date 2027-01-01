"""
Classes or Structs:
    TradeFeedback: Shows gold that is found, spent or stolen above the hero.

Purpose:
    This module makes every change of the purse visible.
    Gold is picked up without a key press, so the player needs a clear sign of it.
    A loss looks different from a gain at first sight.

Description:
    TradeFeedback is an Observer that listens for GoldChangedEvent on the EventBus.
    It adds a floating number and a few sparks to the effects layer.
    It runs on the main thread and never changes the world.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.feedback_context import FeedbackContext
from aog.events.gold_changed_event import GoldChangedEvent
from aog.rendering.constants import GOLD, RED

RISE = 36


class TradeFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [bus.subscribe(GoldChangedEvent, self.on_gold)]

    def on_gold(self, event: GoldChangedEvent) -> None:
        cx, cy = self._c.center(self._c.source.world.hero.eid)
        color = GOLD if event.amount > 0 else RED
        self._c.effects.text(cx, cy - RISE, f"{event.amount:+d} gold", color, 22, 1.3)
        if event.amount > 0:
            self._c.effects.burst(cx, cy, GOLD, 12, 110, size=2, life=0.5)
