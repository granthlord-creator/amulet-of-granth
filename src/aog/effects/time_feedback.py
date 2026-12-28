"""
Classes or Structs:
    TimeFeedback: Shows the rewind effect and revives fallen enemies with a cyan swirl.

Purpose:
    This module makes rewinding time feel like time bending.
    The screen washes blue and shakes a little on every rewind.
    Enemies brought back from death lose their blood stain and gather in a swirl of light.

Description:
    TimeFeedback is an Observer of TimeRewoundEvent, while EchoFeedback shows the Echo itself.
    A banner tells how long the Echo will last, or names the floor when that changed.
    It only touches visual state on the main thread, never the simulation.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.constants import REWIND_FLASH
from aog.effects.feedback_context import FeedbackContext
from aog.events.time_rewound_event import TimeRewoundEvent
from aog.rendering.constants import CYAN

BACK_BANNER_TIME = 1.5
REWIND_SHAKE = 0.15


class TimeFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(TimeRewoundEvent, self.on_rewind),
        ]

    def on_rewind(self, event: TimeRewoundEvent) -> None:
        c = self._c
        if event.floor_changed:
            place = c.source.world.content.place_name(event.floor)
            c.banner.show(f"Back to {place}", BACK_BANNER_TIME)
        elif event.echo_turns:
            c.banner.show(event.promise, BACK_BANNER_TIME)
        c.stage.stop()
        c.stage.wash()
        c.impact.start_rewind()
        c.impact.at_least_shake(REWIND_SHAKE)
        c.effects.flash(*c.center(c.source.world.player.eid), REWIND_FLASH, 9.0, 0.5)
        for eid in event.revived:
            cx, cy = c.center(eid)
            c.effects.radial(cx, cy, CYAN, 14, 24, 90, 0.3, inward=True)
