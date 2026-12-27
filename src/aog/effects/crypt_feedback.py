"""
Classes or Structs:
    CryptFeedback: Shows ringing handbells, smashed bodies and opened coffins.

Purpose:
    This module makes the special turns of the Crypts easy to read.
    A ringing bell changes the whole fight, so it gets the largest sign.
    Breaking a body and opening a coffin show at once that the turn was not wasted.

Description:
    CryptFeedback implements the Observer pattern by subscribing to three events.
    It throws rings, splinters and dust through the shared effects layer.
    It never changes the game, so it can be skipped while turns are simulated.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.feedback_context import FeedbackContext
from aog.events.coffin_opened_event import CoffinOpenedEvent
from aog.events.monster_tolled_event import MonsterTolledEvent
from aog.events.remains_smashed_event import RemainsSmashedEvent
from aog.rendering.camera import Camera
from aog.rendering.constants import RED

BONE_SPLINTERS = (222, 212, 184)
COFFIN_DUST = (150, 128, 108)
TOLL_SHAKE = 0.12


class CryptFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(MonsterTolledEvent, self.on_toll),
            bus.subscribe(RemainsSmashedEvent, self.on_smash),
            bus.subscribe(CoffinOpenedEvent, self.on_open),
        ]

    def on_toll(self, event: MonsterTolledEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.ring(cx, cy)
        self._c.effects.text(cx, cy - 36, "DONG!", RED, 34, 1.0)
        self._c.impact.at_least_shake(TOLL_SHAKE)

    def on_smash(self, event: RemainsSmashedEvent) -> None:
        cx, cy = Camera.tile_center(event.x, event.y)
        self._c.effects.burst(cx, cy + 6, BONE_SPLINTERS, 16, 130, size=3, life=0.5)

    def on_open(self, event: CoffinOpenedEvent) -> None:
        cx, cy = Camera.tile_center(event.x, event.y)
        self._c.effects.burst(cx, cy, COFFIN_DUST, 14, 60, size=3, life=0.8)
