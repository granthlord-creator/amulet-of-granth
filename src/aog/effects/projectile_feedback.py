"""
Classes or Structs:
    ProjectileFeedback: Visual Observer for projectile impacts and new ground zones.

Purpose:
    This module adds sparks where arrows and spells land and a flash when a zone appears.
    The projectiles themselves are drawn from the world, so only the moments need effects.
    Colours come from the events, so every school of magic gets its own look.

Description:
    ProjectileFeedback is an Observer subscribed to ProjectileImpactedEvent and ZoneCreatedEvent.
    It spawns particles on the shared EffectsLayer through the FeedbackContext.
    It runs on the main thread when the GameSession publishes a command's events.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.feedback_context import FeedbackContext
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.events.zone_created_event import ZoneCreatedEvent
from aog.rendering.camera import Camera

IMPACT_PARTICLES = 18
WALL_PARTICLES = 8
ZONE_PARTICLES = 4


class ProjectileFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(ProjectileImpactedEvent, self.on_impact),
            bus.subscribe(ZoneCreatedEvent, self.on_zone),
        ]

    def on_impact(self, event: ProjectileImpactedEvent) -> None:
        cx, cy = Camera.tile_center(event.x, event.y)
        count = IMPACT_PARTICLES if event.target_eid >= 0 else WALL_PARTICLES
        self._c.effects.burst(cx, cy, event.color, count, 160, size=3, life=0.45)

    def on_zone(self, event: ZoneCreatedEvent) -> None:
        for x, y in event.tiles:
            cx, cy = Camera.tile_center(x, y)
            self._c.effects.burst(cx, cy, event.color, ZONE_PARTICLES, 70, size=2, life=0.6)
