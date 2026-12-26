"""
Classes or Structs:
    TimeFeedback: Shows the rewind effect and revives fallen enemies with a cyan swirl.

Purpose:
    This module makes rewinding time feel like time bending.
    The screen washes blue and shakes a little on every rewind.
    Enemies brought back from death lose their blood stain and gather in a swirl of light.

Description:
    TimeFeedback is an Observer of TimeRewoundEvent and the Echo's events on the EventBus.
    A banner tells how long the Echo will last, or names the floor when that changed.
    It only touches visual state on the main thread, never the simulation.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.constants import REWIND_FLASH
from aog.effects.feedback_context import FeedbackContext
from aog.events.echo_appeared_event import EchoAppearedEvent
from aog.events.echo_faded_event import EchoFadedEvent
from aog.events.time_rewound_event import TimeRewoundEvent
from aog.rendering.constants import CYAN

BACK_BANNER_TIME = 1.5
REWIND_SHAKE = 0.15


class TimeFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(TimeRewoundEvent, self.on_rewind),
            bus.subscribe(EchoAppearedEvent, self.on_echo),
            bus.subscribe(EchoFadedEvent, self.on_echo_faded),
        ]

    def on_echo(self, event: EchoAppearedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.radial(cx, cy, CYAN, 20, 28, 110, 0.35, inward=True)
        self._c.effects.text(cx, cy - 30, "ECHO", CYAN, 24, 0.9)

    def on_echo_faded(self, event: EchoFadedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.rising(cx, cy, CYAN, 18)

    def on_rewind(self, event: TimeRewoundEvent) -> None:
        c = self._c
        if event.floor_changed:
            place = c.source.world.content.place_name(event.floor)
            c.banner.show(f"Back to {place}", BACK_BANNER_TIME)
        elif event.echo_turns:
            turns = f"{event.echo_turns} turn{'s' * (event.echo_turns > 1)}"
            c.banner.show(f"Your Echo will relive {turns}", BACK_BANNER_TIME)
        c.stage.stop()
        c.stage.wash()
        c.impact.start_rewind()
        c.impact.at_least_shake(REWIND_SHAKE)
        c.effects.flash(*c.center(c.source.world.player.eid), REWIND_FLASH, 9.0, 0.5)
        for eid in event.revived:
            cx, cy = c.center(eid)
            c.effects.radial(cx, cy, CYAN, 14, 24, 90, 0.3, inward=True)
