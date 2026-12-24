"""
Classes or Structs:
    ProjectileFeedback: Visual Observer for projectile impacts and new ground zones.

Purpose:
    This module adds sparks where arrows and spells land and a flash when a zone appears.
    Exploding spells light up the room and fill every tile they really hit.
    Each school of magic gets its own particles, so a glance tells fire from frost.

Description:
    ProjectileFeedback is an Observer subscribed to ProjectileImpactedEvent and ZoneCreatedEvent.
    The event names its spell, and the spell's template tells how far the blast reaches.
    It runs on the main thread when the GameSession publishes a command's events.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.core.types import Color
from aog.effects.color_math import dimmed
from aog.effects.constants import FLASH_SHARE, SPARK
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import EMBER, MAGIC, SMOKE, SPARK_STREAK
from aog.events.bomb_exploded_event import BombExplodedEvent
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.events.zone_created_event import ZoneCreatedEvent
from aog.rendering.camera import Camera

IMPACT_PARTICLES = 18
WALL_PARTICLES = 8
BLAST_PARTICLES = 14
ZONE_PARTICLES = 4
BLAST_SHAKE = 0.4
IMPACT_SPREAD = 8


class ProjectileFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(ProjectileImpactedEvent, self.on_impact),
            bus.subscribe(ZoneCreatedEvent, self.on_zone),
            bus.subscribe(BombExplodedEvent, self.on_bomb),
        ]

    def on_impact(self, event: ProjectileImpactedEvent) -> None:
        cx, cy = Camera.tile_center(event.x, event.y)
        fx, spell = self._c.effects, self._c.source.world.content.spells.get(event.spell)
        count = IMPACT_PARTICLES if event.target_eid >= 0 else WALL_PARTICLES
        if spell is None:
            fx.burst(cx, cy, event.color, count, 160, size=3, life=0.45)
            fx.burst(cx, cy, SPARK, 5, 240, size=2, life=0.2, style=SPARK_STREAK)
            return
        styles = self._c.styles.of(spell.color) or (MAGIC,)
        for style in styles:
            fx.burst(
                cx,
                cy,
                event.color,
                count // len(styles) + 4,
                190,
                size=3,
                life=0.7,
                style=style,
                spread=IMPACT_SPREAD,
            )
        light = dimmed(event.color, FLASH_SHARE)
        if spell.burst:
            self._blast(event.x, event.y, spell.burst, event.color)
        else:
            fx.flash(cx, cy, light, 4.0, 0.3)

    def on_bomb(self, event: BombExplodedEvent) -> None:
        self._blast(event.x, event.y, event.radius, event.color)

    def _blast(self, tile_x: int, tile_y: int, burst: int, color: Color) -> None:
        """Flames on every tile of the explosion, a ring, smoke and a bright flash."""
        fx, world = self._c.effects, self._c.source.world
        styles = self._c.styles.of(color) or (EMBER,)
        for x in range(tile_x - burst, tile_x + burst + 1):
            for y in range(tile_y - burst, tile_y + burst + 1):
                if not world.game_map.in_bounds(x, y) or not world.visible[x, y]:
                    continue
                cx, cy = Camera.tile_center(x, y)
                for style in styles:
                    count = BLAST_PARTICLES // len(styles)
                    fx.burst(
                        cx, cy, color, count, 120, size=4, life=0.8, style=style, spread=15
                    )
                if EMBER in styles:
                    fx.burst(cx, cy, color, 2, 60, size=5, life=1.3, style=SMOKE, spread=15)
        cx, cy = Camera.tile_center(tile_x, tile_y)
        fx.ring(cx, cy, 0.3)
        fx.flash(cx, cy, dimmed(color, FLASH_SHARE), burst + 5.0, 0.55)
        self._c.impact.at_least_shake(BLAST_SHAKE)

    def on_zone(self, event: ZoneCreatedEvent) -> None:
        styles = self._c.styles.of(event.color) or (MAGIC,)
        for x, y in event.tiles:
            cx, cy = Camera.tile_center(x, y)
            for style in styles:
                self._c.effects.burst(
                    cx,
                    cy,
                    event.color,
                    ZONE_PARTICLES,
                    70,
                    size=3,
                    life=0.7,
                    style=style,
                    spread=14,
                )
