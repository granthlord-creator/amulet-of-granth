"""
Classes or Structs:
    SpellFeedback: Visual Observer for instant spells of every school.

Purpose:
    This module makes instant spells visible on exactly the tiles they reach.
    Wind whirls around the centre, earth throws up rock and shakes the ground, and blood sprays.
    Without it, spells that miss everyone would leave no trace at all.

Description:
    SpellFeedback is an Observer of SpellReleasedEvent on the EventBus.
    Particle styles come from the ElementStyleBook, so duo spells show both of their schools.
    Spells that leave a zone are skipped, because the zone brings its own particles.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.color_math import dimmed
from aog.effects.constants import FLASH_SHARE
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import CHIP, GUST, MAGIC
from aog.events.spell_released_event import SpellReleasedEvent
from aog.rendering.camera import Camera
from aog.rendering.constants import TILE

SINGLE_PARTICLES = 16
AREA_PARTICLES = 6
MAX_PARTICLES = 220
SWIRL_PARTICLES = 60
QUAKE_SHAKE = 0.45


class SpellFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [bus.subscribe(SpellReleasedEvent, self.on_released)]

    def on_released(self, event: SpellReleasedEvent) -> None:
        world, fx = self._c.source.world, self._c.effects
        spell = world.content.spells.get(event.spell)
        if spell is None or spell.ground:
            return
        tiles = [t for t in event.tiles if world.game_map.in_bounds(*t) and world.visible[t]]
        if not tiles:
            return
        styles = self._c.styles.of(spell.color) or (MAGIC,)
        reach = max(max(abs(x - event.center[0]), abs(y - event.center[1])) for x, y in tiles)
        cx, cy = Camera.tile_center(*event.center)
        for style in styles:
            if style is GUST and reach:
                fx.swirl(cx, cy, spell.color, SWIRL_PARTICLES, (reach + 0.5) * TILE, style)
                continue
            count = AREA_PARTICLES if reach else SINGLE_PARTICLES
            count = max(2, min(count, MAX_PARTICLES // (len(tiles) * len(styles))))
            for x, y in tiles:
                tx, ty = Camera.tile_center(x, y)
                fx.burst(
                    tx, ty, spell.color, count, 130, size=3, life=0.8, style=style, spread=13
                )
        if CHIP in styles and reach:
            self._c.impact.at_least_shake(QUAKE_SHAKE)
        fx.flash(cx, cy, dimmed(spell.color, FLASH_SHARE), reach + 3.5, 0.4)
