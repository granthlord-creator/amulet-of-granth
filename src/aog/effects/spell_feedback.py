"""
Classes or Structs:
    SpellFeedback: Observer that shows every spell and whom it strikes.

Purpose:
    This observer turns the magic of a cast into its drawn effect.
    The opening belongs to the caster or the chosen tile, and each victim gets a part of its own.
    Creatures flinch in the colour of the spell at the moment it reaches them.

Description:
    SpellFeedback listens to released and struck spells and drives the EffectStage.
    Chained victims are told apart by the order in which the rules reached them.
    Magic that nobody can see is left out.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.color_math import dimmed
from aog.effects.constants import FLASH_SHARE
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import CHIP
from aog.effects.vfx import Anchor
from aog.effects.vfx.constants import CASTER, PREVIOUS, TARGET
from aog.events.spell_released_event import SpellReleasedEvent
from aog.events.spell_struck_event import SpellStruckEvent
from aog.rendering.camera import Camera
from aog.rendering.hero_pose import HeroPose

QUAKE_SHAKE = 0.45
GLOW_TIME = 0.7
WIND_STEP = "wind_step"


class SpellFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self._center: Anchor | None = None
        self.subscriptions = [
            bus.subscribe(SpellReleasedEvent, self.on_released),
            bus.subscribe(SpellStruckEvent, self.on_struck),
        ]

    def on_released(self, event: SpellReleasedEvent) -> None:
        c, notes = self._c, self._c.stage.notes
        spell = c.source.world.content.spells.get(event.spell)
        if spell is None:
            return
        source = c.anchor(event.eid)
        if event.origin is not None and event.origin != source.tile:
            source = Anchor.on_tile(*event.origin)
        caster, target = source, Anchor.on_tile(*event.center)
        notes.begin(spell.key, event.eid, caster)
        self._center = target
        visual = c.visuals.get(event.eid)
        if visual is not None:
            here = c.entity(event.eid).position
            visual.strike_pose(HeroPose.CAST, event.center[0] - here.x)
        tiles = event.tiles or (event.center,)
        if not any(c.seen(tile) for tile in (event.center, caster.tile, *tiles)):
            return
        if not spell.is_self_cast:
            c.stage.play(f"cast_{spell.schools[0]}", caster)
        if spell.key != WIND_STEP:
            c.stage.play(spell.key, caster, target)
        cx, cy = Camera.tile_center(*event.center)
        reach = max(max(abs(x - event.center[0]), abs(y - event.center[1])) for x, y in tiles)
        c.effects.flash(cx, cy, dimmed(spell.color, FLASH_SHARE), reach + 3.5, GLOW_TIME)
        if CHIP in c.styles.of(spell.color) and reach:
            c.impact.at_least_shake(QUAKE_SHAKE)

    def on_struck(self, event: SpellStruckEvent) -> None:
        c, stage = self._c, self._c.stage
        notes = stage.notes
        sheet, victim = stage.book.get(event.spell), c.anchor(event.victim)
        if sheet is None or event.victim == event.eid:
            return
        if notes.act != event.spell:
            notes.begin(event.spell, event.eid, victim)
            self._center = victim
        assert notes.previous is not None and self._center is not None
        travel = notes.arrivals.get(event.victim, notes.travels.get(event.spell, 0.0))
        delay = travel + sheet.hit + notes.order * sheet.stagger
        notes.arrivals[event.victim] = delay
        spell = c.source.world.content.spells[event.spell]
        notes.hues[event.victim] = spell.color
        visual = c.visuals.get(event.victim)
        if visual is not None:
            stage.later(delay, lambda: visual.flinch(spell.color))
        if not c.seen(victim.tile):
            return
        if not (sheet.others_only and victim.tile == self._center.tile):
            points = {
                CASTER: c.anchor(event.eid),
                TARGET: self._center,
                PREVIOUS: notes.previous,
            }
            stage.strike(event.spell, victim, points, notes.order, travel)
        notes.previous = victim
        notes.order += 1
