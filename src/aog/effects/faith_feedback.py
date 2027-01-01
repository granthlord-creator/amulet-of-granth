"""
Classes or Structs:
    FaithFeedback: Shows how a god feels about what the hero just did.

Purpose:
    This module makes a change of Favour visible the moment it happens.
    Players learn their god's taste by seeing it, not by reading a table.
    Praise and anger look different at a glance.

Description:
    FaithFeedback is an Observer of FavourChangedEvent on the EventBus.
    Gains float up in the god's color, losses in red, and big moments get a drawn effect.
    It runs on the main thread and only touches the effects layer.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.core.types import Color
from aog.effects.color_math import dimmed
from aog.effects.constants import FLASH_SHARE
from aog.effects.divine_art import GRACE, SELF_GIVEN
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import MAGIC
from aog.events.favour_changed_event import FavourChangedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.rendering.constants import RED
from aog.systems.faith.constants import FAVOUR, LOVE, PORTAL, REDCAP, RELIC

RISE = 52
# The old god rages before the new one says hello.
AFTER_WRATH = 1.6
# Favour that is worth a pillar of light: a deed the god loves, or a new follower.
GRACE_FROM = FAVOUR[LOVE]
MOODS = frozenset({"scolded", "wrath"})


class FaithFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(FavourChangedEvent, self.on_favour),
            bus.subscribe(StatusAppliedEvent, self.on_status),
        ]

    def on_favour(self, event: FavourChangedEvent) -> None:
        source = self._c.source
        god = source.rules.content.gods[event.god]
        cx, cy = self._c.center(source.world.hero.eid)
        color = god.color if event.amount > 0 else RED
        self._c.effects.text(cx, cy - RISE, f"{event.amount:+d} Favour", color, 24, 1.6)
        self._c.effects.burst(cx, cy, color, 14, 120, size=2, life=0.6, style=MAGIC)
        if event.amount >= GRACE_FROM:
            angry = any(t.track.key.startswith("wrath_") for t in self._c.stage.tracks)
            grace = f"{GRACE}{event.god}"
            self._c.stage.later(
                AFTER_WRATH if angry else 0.0, lambda: self._show(grace, god.color)
            )

    def on_status(self, event: StatusAppliedEvent) -> None:
        """A scolding, a wrath, a mushroom or a gift, each with its own picture."""
        if event.status in (REDCAP, PORTAL) or event.status in SELF_GIVEN:
            self._c.stage.play(event.status, self._c.anchor(event.eid))
        faith = self._c.source.world.hero.faith
        if event.status == RELIC and faith is not None:
            giver = self._c.source.rules.content.gods[faith.god]
            self._show(f"{GRACE}{giver.key}", giver.color)
        mood, _, name = event.status.partition("_")
        god = self._c.source.rules.content.gods.get(name)
        if god is not None and mood in MOODS:
            self._show(event.status, RED)

    def _show(self, key: str, glow: Color) -> None:
        eid = self._c.source.world.hero.eid
        cx, cy = self._c.center(eid)
        self._c.stage.play(key, self._c.anchor(eid))
        self._c.effects.flash(cx, cy, dimmed(glow, FLASH_SHARE), 5.0, 1.1)
