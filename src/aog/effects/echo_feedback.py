"""
Classes or Structs:
    EchoFeedback: Shows everything an Echo does as golden sand mixed with its class.

Purpose:
    This module makes the Sands of Time look different in the hands of every class.
    Steel flashes with gold for a Warrior, and a Blood Warlock's burst is specked with it.
    The rules only publish events, so no effect can ever change a fight.

Description:
    EchoFeedback is an Observer that picks an EchoPalette by the class of the Echo.
    Each class has a flourish of its own, chosen from a table of small Strategy methods.
    All particles come from the shared pool, and nothing here uses the world's random stream.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from itertools import pairwise

from aog.core.event_bus import EventBus
from aog.core.types import Point
from aog.ecs.echo_state import ECHO_EID
from aog.effects.echo_palette import (
    GRAIN,
    SAND_GOLD,
    SAND_LIGHT,
    EchoPalette,
    palette_of,
)
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import GORE, SCHOOL_STYLES
from aog.effects.vfx.afterimage import Afterimage
from aog.effects.vfx.anchor import Anchor
from aog.events.echo_appeared_event import EchoAppearedEvent
from aog.events.echo_burst_event import EchoBurstEvent
from aog.events.echo_deed_event import EchoDeedEvent
from aog.events.echo_faded_event import EchoFadedEvent
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.shadow_struck_event import ShadowStruckEvent
from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.systems.echo.constants import LIVING_FLASK
from aog.systems.elements.element_choice import ElementChoice

BURST_DROPS, BURST_TIME, BURST_SHAKE = 44, 0.35, 0.3
BURST_LIFE = 0.8
SHADOW_PACE = 0.09
SLASH_REACH, SLASH_STEPS = 30, 9
TRAIL_GAP = 10
GORE_DROPS = 60
BLOOD = "blood_warlock"
BURST_ART = {LIVING_FLASK: "bomb", BLOOD: "gore_death_1"}
Flourish = Callable[[float, float, EchoPalette, EchoDeedEvent], None]


class EchoFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self._flourishes: dict[str, Flourish] = {
            "warrior": self._slash,
            "rogue": self._vanish,
            "berserker": self._shout,
            "paladin": self._bless,
            "ranger": self._streak,
            "monk": self._shout,
            "elementalist": self._fuse,
        }
        self.subscriptions = [
            bus.subscribe(EchoAppearedEvent, self.on_appeared),
            bus.subscribe(EntityMovedEvent, self.on_moved),
            bus.subscribe(EchoFadedEvent, self.on_faded),
            bus.subscribe(EchoBurstEvent, self.on_burst),
            bus.subscribe(EchoDeedEvent, self.on_deed),
            bus.subscribe(ShadowStruckEvent, self.on_shadow),
        ]

    def _palette(self) -> EchoPalette:
        echo = self._c.source.world.echo
        return palette_of(echo.kind if echo is not None else "")

    def _mix(self, x: float, y: float, look: EchoPalette, count: int, speed: float) -> None:
        """Half the matter of the class and half golden sand, flying apart together."""
        effects = self._c.effects
        effects.burst(
            x, y, look.color, count, speed, size=3, life=BURST_LIFE, style=look.matter
        )
        effects.burst(x, y, SAND_GOLD, count, speed * 0.8, life=BURST_LIFE * 1.3, style=GRAIN)

    def on_appeared(self, event: EchoAppearedEvent) -> None:
        look, effects = self._palette(), self._c.effects
        x, y = self._c.center(event.eid)
        effects.radial(x, y, look.color, 16, 30, 110, 0.35, inward=True)
        effects.swirl(x, y, SAND_GOLD, 26, 26, GRAIN)
        effects.flash(x, y, look.shine, 4.0, 0.4)

    def on_moved(self, event: EntityMovedEvent) -> None:
        """The Echo loses a little sand with every step."""
        if event.eid != ECHO_EID or not self._c.seen((event.from_x, event.from_y)):
            return
        x, y = Camera.tile_center(event.from_x, event.from_y)
        look = self._palette()
        self._c.effects.burst(x, y + 8, SAND_GOLD, 5, 40, size=2, life=0.8, style=GRAIN)
        self._c.effects.burst(x, y + 8, look.color, 3, 40, size=2, life=0.6, style=look.matter)

    def on_faded(self, event: EchoFadedEvent) -> None:
        look, effects = self._palette(), self._c.effects
        x, y = self._c.center(event.eid)
        effects.rising(x, y, look.color, 10)
        effects.burst(x, y, SAND_GOLD, 24, 70, life=1.1, style=GRAIN, spread=9)

    def on_burst(self, event: EchoBurstEvent) -> None:
        """The Echo flies apart in the color of what was in it, specked with gold."""
        c = self._c
        if not c.seen((event.x, event.y)):
            return
        look = EchoPalette(event.color, palette_of(event.kind).matter)
        x, y = Camera.tile_center(event.x, event.y)
        speed = (event.radius + 0.5) * TILE / BURST_TIME
        c.effects.radial(x, y, event.color, BURST_DROPS, 8, speed, BURST_TIME)
        c.effects.radial(x, y, SAND_LIGHT, BURST_DROPS // 2, 4, speed * 0.8, BURST_TIME)
        c.effects.burst(x, y, event.color, BURST_DROPS // 2, speed, size=4, life=0.6)
        self._mix(x, y, look, BURST_DROPS, speed)
        art = BURST_ART.get(event.kind)
        if art is not None:
            c.stage.play(art, target=Anchor(x, y))
        if event.kind == BLOOD:
            c.effects.burst(x, y, event.color, GORE_DROPS, speed * 1.2, 0, -0.4, 6, 1.0, GORE)
            c.effects.burst(x, y, SAND_LIGHT, GORE_DROPS, speed, 0, -0.4, 4, 1.2, GRAIN)
        c.effects.flash(x, y, look.shine, event.radius + 5.0, 0.55)
        c.impact.at_least_shake(BURST_SHAKE)

    def on_shadow(self, event: ShadowStruckEvent) -> None:
        """Each copy of a Monk stays visible for a moment where it struck."""
        c, tile = self._c, (event.x, event.y)
        waiting = sum(image.age <= 0 for image in c.stage.afterimages)
        wait, look = waiting * SHADOW_PACE, self._palette()
        c.stage.afterimages.append(Afterimage(tile, event.target, -wait))
        if c.seen(tile):
            x, y = Camera.tile_center(*tile)
            c.stage.later(wait, lambda: self._mix(x, y, look, 7, 150))

    def on_deed(self, event: EchoDeedEvent) -> None:
        flourish = self._flourishes.get(event.kind)
        if flourish is None or not self._c.seen(event.tile):
            return
        look = palette_of(event.kind)
        x, y = Camera.tile_center(*event.tile)
        flourish(x, y, look, event)
        self._c.effects.flash(x, y, look.shine, 5.0, 0.45)

    def _slash(self, x: float, y: float, look: EchoPalette, event: EchoDeedEvent) -> None:
        """Two crossing cuts, one of steel and one of gold."""
        effects = self._c.effects
        for side, color, style in ((1, look.color, look.matter), (-1, SAND_GOLD, GRAIN)):
            for step in range(-SLASH_STEPS, SLASH_STEPS + 1):
                reach = step / SLASH_STEPS * SLASH_REACH
                spot = x + reach, y + reach * side
                effects.burst(*spot, color, 2, 60, 0.7, 0.7 * side, life=0.5, style=style)
        self._mix(x, y, look, 14, 210)
        self._c.impact.at_least_shake(BURST_SHAKE)

    def _vanish(self, x: float, y: float, look: EchoPalette, event: EchoDeedEvent) -> None:
        """Violet smoke closes around the Rogue, and gold dust trickles out of it."""
        assert look.haze is not None
        self._c.effects.burst(x, y, look.color, 12, 60, size=5, life=0.9, style=look.haze)
        self._mix(x, y, look, 20, 90)

    def _shout(self, x: float, y: float, look: EchoPalette, event: EchoDeedEvent) -> None:
        """A wave runs outward, first in the class's color and then in gold."""
        effects = self._c.effects
        effects.ring(x, y)
        effects.radial(x, y, look.color, 36, 10, 230, 0.4)
        effects.radial(x, y, SAND_GOLD, 24, 4, 170, 0.5)
        self._mix(x, y, look, 12, 170)

    def _bless(self, x: float, y: float, look: EchoPalette, event: EchoDeedEvent) -> None:
        """Light rises around the Echo as it kneels."""
        self._mix(x, y, look, 18, 80)
        self._c.effects.rising(x, y, SAND_LIGHT, 16)

    def _streak(self, x: float, y: float, look: EchoPalette, event: EchoDeedEvent) -> None:
        """Leaves and sand hang in the air on the way the arrow took."""
        for start, end in pairwise(event.way):
            self._line(start, Camera.tile_center(*end), look)
        self._mix(x, y, look, 12, 170)

    def _line(self, origin: Point, end: tuple[float, float], look: EchoPalette) -> None:
        sx, sy = Camera.tile_center(*origin)
        steps = max(1, int(math.dist((sx, sy), end) / TRAIL_GAP))
        for step in range(steps):
            part = step / steps
            spot = sx + (end[0] - sx) * part, sy + (end[1] - sy) * part
            gold = step % 2 == 0
            color, style = (SAND_GOLD, GRAIN) if gold else (look.color, look.matter)
            self._c.effects.burst(*spot, color, 2, 26, size=2, life=0.7, style=style)

    def _fuse(self, x: float, y: float, look: EchoPalette, event: EchoDeedEvent) -> None:
        """Both elements chase each other around a heart of gold."""
        effects = self._c.effects
        for element in ElementChoice.known(self._c.source.world.hero)[:2]:
            style = SCHOOL_STYLES.get(element, look.matter)
            effects.swirl(x, y, look.color, 24, 36, style)
        effects.swirl(x, y, SAND_GOLD, 30, 24, GRAIN)
        effects.radial(x, y, SAND_LIGHT, 20, 6, 150, 0.35)
