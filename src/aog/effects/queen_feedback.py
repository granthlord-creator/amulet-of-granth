"""
Classes or Structs:
    QueenFeedback: Shows what Queen Ossaria does and how her coffins break.

Purpose:
    This module gives the last fight of the Crypts its particles.
    Every attack that lands is seen on the tiles it hit.
    It also lets the Queen glide into her grave instead of dying where she stands.

Description:
    QueenFeedback implements the Observer pattern by subscribing to two events.
    LOOKS maps each act to a color and to how many sparks one tile gets.
    Reads the world only, and never changes the rules.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.core.types import Color
from aog.effects.feedback_context import FeedbackContext
from aog.events.coffin_struck_event import CoffinStruckEvent
from aog.events.queen_acted_event import QueenActedEvent
from aog.rendering.camera import Camera
from aog.systems.court.constants import (
    BARRIER_ACT,
    BARRIER_BLUE,
    BURIAL_ACT,
    HANDS_ZONE,
    QUEEN_RED,
    SWEEP_ZONE,
    UNVEIL_ACT,
    VEIL_ZONE,
)

STONE = (112, 106, 128)
EARTH = (104, 84, 72)
LOOKS: dict[str, tuple[Color, int]] = {
    SWEEP_ZONE: (QUEEN_RED, 5),
    HANDS_ZONE: (EARTH, 9),
    VEIL_ZONE: (QUEEN_RED, 1),
}
GLIDE_TIME, SINK_TIME = 1.1, 0.8


class QueenFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(QueenActedEvent, self.on_act),
            bus.subscribe(CoffinStruckEvent, self.on_coffin),
        ]

    def on_act(self, event: QueenActedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        effects = self._c.effects
        if event.act == BURIAL_ACT:
            self._bury(event)
        elif event.act == BARRIER_ACT:
            effects.radial(cx, cy, BARRIER_BLUE, 28, 90, 170, 0.5, inward=True)
            effects.flash(cx, cy, BARRIER_BLUE, 5.0, 0.4)
        elif event.act == UNVEIL_ACT:
            effects.radial(cx, cy, QUEEN_RED, 18, 10, 90, 0.7)
        else:
            color, count = LOOKS[event.act]
            for tile in event.tiles:
                x, y = Camera.tile_center(*tile)
                effects.burst(x, y, color, count, 90, size=3, life=0.5)
            self._c.impact.at_least_shake(0.3)

    def on_coffin(self, event: CoffinStruckEvent) -> None:
        cx, cy = Camera.tile_center(event.x, event.y)
        self._c.effects.burst(cx, cy, STONE, 34 if event.broken else 12, 150, size=3, life=0.7)
        self._c.impact.at_least_shake(0.45 if event.broken else 0.2)
        if event.broken:
            self._c.effects.flash(cx, cy, BARRIER_BLUE, 4.0, 0.35)

    def _bury(self, event: QueenActedEvent) -> None:
        """Send the falling figure of the Queen to her grave before it fades."""
        monster = self._c.entity(event.eid).monster
        assert monster is not None
        for figure in self._c.stage.fallen:
            if figure.kind == monster.kind and event.tiles:
                figure.goal = Camera.tile_center(*event.tiles[0])
                figure.glide, figure.span = GLIDE_TIME, SINK_TIME
