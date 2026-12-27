"""
Classes or Structs:
    ElementFeedback: Shows elemental bursts and reactions.

Purpose:
    This module makes every reaction look and read differently.
    A word floats over the enemy, and a picture shows what the second element did.
    Elemental Burst also looks like the element it used.

Description:
    ElementFeedback listens to the two element events on the EventBus.
    It waits until the bolt or spell has reached the enemy, like all other wounds.
    The drawings are effect sheets named after what happens and the element.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.color_math import dimmed
from aog.effects.constants import FLASH_SHARE
from aog.effects.feedback_context import FeedbackContext
from aog.effects.vfx import Anchor
from aog.events.element_burst_event import ElementBurstEvent
from aog.events.element_reacted_event import ElementReactedEvent
from aog.systems.elements.constants import (
    EARTH,
    ELEMENT_COLORS,
    FIRE,
    FROST,
    LIGHTNING,
    WIND,
)

WORDS = {
    FIRE: "EXPLOSION!",
    FROST: "FREEZE!",
    LIGHTNING: "LIGHTNING!",
    EARTH: "ROOTS!",
    WIND: "SPREAD!",
}
BLAST_SHAKE = 0.35


class ElementFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(ElementBurstEvent, self.on_burst),
            bus.subscribe(ElementReactedEvent, self.on_reaction),
        ]

    def on_burst(self, event: ElementBurstEvent) -> None:
        spot = Anchor.on_tile(*event.center)
        self._c.stage.play(f"burst_{event.element}", target=spot)
        color = dimmed(ELEMENT_COLORS[event.element], FLASH_SHARE)
        self._c.effects.flash(spot.x, spot.y, color, 5.0, 0.6)

    def on_reaction(self, event: ElementReactedEvent) -> None:
        spots = [self._c.anchor(event.eid)]
        if event.second == LIGHTNING:
            spots += [self._c.anchor(eid) for eid in event.reached]
        wait = self._c.stage.notes.wait(event.eid)
        self._c.stage.later(wait, lambda: self._show(event.second, spots))

    def _show(self, element: str, spots: list[Anchor]) -> None:
        c, color, center = self._c, ELEMENT_COLORS[element], spots[0]
        if not any(c.seen(spot.tile) for spot in spots):
            return
        c.effects.text(center.x, center.y - 44, WORDS[element], color, 26, 1.1)
        c.effects.flash(center.x, center.y, dimmed(color, FLASH_SHARE), 5.0, 0.5)
        for spot in spots:
            c.stage.strike(f"react_{element}", spot, {})
        if element == FIRE:
            c.impact.at_least_shake(BLAST_SHAKE)
