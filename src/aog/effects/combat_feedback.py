"""
Classes or Structs:
    CombatFeedback: Turns hits, misses, deaths and cleaves into blood, numbers and shake.

Purpose:
    This module gives every blow in combat a visible and felt reaction.
    Attackers lunge, defenders are knocked back and flash, and damage numbers pop out.
    Deaths spray blood, leave a stain and briefly freeze the frame.

Description:
    CombatFeedback implements the Observer pattern by subscribing to combat events on the EventBus.
    It reads positions from the current world through FeedbackContext.
    It only touches visual state on the main thread, never the simulation.
"""

from __future__ import annotations

import math

from aog.core.event_bus import EventBus
from aog.core.types import Color, Point
from aog.ecs.entity import Entity
from aog.effects.constants import (
    CRIT_FLASH,
    DEATH_FLASH,
    DEATH_SPARK,
    PLAYER_BLOOD,
    SPARK,
)
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import MAGIC, SMOKE, SPARK_STREAK
from aog.effects.vfx import Anchor
from aog.effects.vfx.constants import GORE_CRIT, GORE_DEATH, GORE_LIGHT
from aog.effects.vfx.fallen_figure import FallenFigure
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.cleave_swung_event import CleaveSwungEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.rendering.camera import Camera
from aog.rendering.constants import CYAN, GOLD, GREY, PURPLE, RED, WHITE
from aog.rendering.puppets import Motion, Performance
from aog.rendering.puppets.bodies.techniques import TECHNIQUES
from aog.rendering.puppets.constants import LEAD
from aog.rendering.puppets.plan_book import PlanBook

HIT_TEXT = 30
CRIT_TEXT = 42
MELEE_REACH = 2.0
GORE_LOOKS = 2
DEATH_LOOKS = 3
SWING_PUSH = 0.35
LYING_TIME = 0.55


class CombatFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(AttackHitEvent, self.on_hit),
            bus.subscribe(AttackMissedEvent, self.on_miss),
            bus.subscribe(EntityDiedEvent, self.on_death),
            bus.subscribe(CleaveSwungEvent, self.on_cleave),
        ]

    def blood_of(self, entity: Entity) -> Color:
        if entity.is_echo:
            return CYAN
        if entity.is_player:
            return PLAYER_BLOOD
        return self._c.source.rules.content.monsters[entity.monster.kind].blood

    def on_hit(self, event: AttackHitEvent) -> None:
        c, notes = self._c, self._c.stage.notes
        attacker, defender = c.entity(event.attacker), c.entity(event.defender)
        dx = defender.position.x - attacker.position.x
        dy = defender.position.y - attacker.position.y
        length = math.hypot(dx, dy) or 1
        magic = event.defender in notes.hues
        melee = length < MELEE_REACH and not magic
        wait = notes.wait(event.defender, event.attacker)
        if melee:
            wait += self._swing(attacker, dx)
        notes.arrivals[event.defender] = wait
        if event.damage:
            notes.wounds.add((event.attacker, event.defender))
        lunge = c.visuals.get(event.attacker)
        if lunge is not None and melee:
            # A figure that swings already leans to the side, so it is pushed less that way.
            share = SWING_PUSH if c.visuals.lively else 1.0
            lunge.push(dx / length * share, dy / length, 12)
        heading = (dx / length, dy / length)
        c.stage.later(wait, lambda: self._show_hit(event, attacker, defender, heading, magic))

    def _swing(self, attacker: Entity, toward: float) -> float:
        """Let the attacker strike, and tell how long the blow is on its way."""
        visuals = self._c.visuals
        visual = visuals.get(attacker.eid)
        if not visuals.lively or visual is None:
            return 0.0
        if visual.act.just_began:
            # The ability that struck this blow already shows its own move.
            technique = TECHNIQUES.get(visual.act.motion)
            return technique.lead if technique is not None else 0.0
        visual.act.start(Motion.STRIKE, toward)
        return LEAD if attacker.is_player else PlanBook.shared().lead(attacker.monster.kind)

    def _show_hit(
        self,
        event: AttackHitEvent,
        attacker: Entity,
        defender: Entity,
        heading: tuple[float, float],
        magic: bool,
    ) -> None:
        c, fx, (dx, dy) = self._c, self._c.effects, heading
        knock = c.visuals.get(event.defender)
        if knock is not None:
            knock.push(dx, dy, 10 if event.crit else 6)
            knock.act.face(-dx)
            if not magic:
                knock.flinch()
        cx, cy = Camera.tile_center(*defender.position.point)
        if event.damage and not magic:
            self._gore(GORE_CRIT if event.crit else GORE_LIGHT, defender, heading)
            fx.burst(cx, cy, SPARK, 5, 320, dx, dy, size=2, life=0.18, style=SPARK_STREAK)
        color = RED if defender.is_player else (GOLD if event.crit else WHITE)
        label = f"{event.damage}!" if event.crit else str(event.damage)
        if defender.is_echo:
            color = CYAN
        if not event.damage:
            color = CYAN
        size = CRIT_TEXT if event.crit else HIT_TEXT
        fx.text(cx + fx.rng.uniform(-6, 6), cy - 14, label, color, size)
        if event.crit:
            fx.flash(cx, cy, CRIT_FLASH, 4.0, 0.22)
        if 0 < event.elemental < event.damage and not magic:
            fx.burst(cx, cy, PURPLE, 8, 140, dx, dy, size=2, life=0.4, style=MAGIC)
        if defender.is_echo:
            return
        if attacker.is_player:
            c.impact.freeze(0.11 if event.crit else 0.06)
            c.impact.add_shake(0.55 if event.crit else 0.28)
        else:
            c.impact.add_shake(0.35)
            c.impact.hurt = 0.35 if event.damage else c.impact.hurt

    def _gore(self, kind: str, victim: Entity, heading: tuple[float, float]) -> None:
        """Throw blood away from the blow, in the colour of whoever bleeds."""
        dx, dy = self._splash(victim.position.point, heading)
        way = "side" if abs(dx) >= abs(dy) else ("down" if dy > 0 else "up")
        look = self._c.effects.rng.randrange(GORE_LOOKS)
        spot = Anchor.on_tile(*victim.position.point)
        self._c.stage.bleed(
            f"{kind}_{way}_{look}", spot, self.blood_of(victim), victim.eid, dx < 0
        )

    def _splash(self, spot: Point, heading: tuple[float, float]) -> tuple[float, float]:
        """Blood that would fly into a wall splashes back from it."""
        (x, y), (dx, dy) = spot, heading
        ahead = (x + round(dx), y) if abs(dx) >= abs(dy) else (x, y + round(dy))
        game_map = self._c.source.world.game_map
        blocked = not game_map.in_bounds(*ahead) or not game_map.walkable[ahead]
        return (-dx, -dy) if blocked else heading

    def on_miss(self, event: AttackMissedEvent) -> None:
        defender = self._c.entity(event.defender)
        cx, cy = self._c.center(event.defender)
        attacker = self._c.entity(event.attacker)
        dx = defender.position.x - attacker.position.x
        if max(abs(dx), abs(defender.position.y - attacker.position.y)) < MELEE_REACH:
            self._swing(attacker, dx)
        label, color = ("dodge", CYAN) if defender.is_player else ("miss", GREY)
        self._c.effects.text(cx, cy - 14, label, color, 26)

    def on_death(self, event: EntityDiedEvent) -> None:
        c, victim = self._c, self._c.entity(event.eid)
        wait, spot = c.stage.notes.wait(event.eid), c.anchor(event.eid)
        if victim.monster is not None and c.seen(spot.tile):
            figure = FallenFigure(victim.monster.kind, spot.x, spot.y, wait)
            if c.visuals.lively:
                figure.act, figure.span = self._last_stand(victim), LYING_TIME
            c.stage.fallen.append(figure)
        c.stage.later(wait, lambda: self._show_death(victim, spot))

    def _last_stand(self, victim: Entity) -> Performance:
        """A dying monster faces the hero, and it reels until the last blow lands."""
        act = Performance()
        act.start(Motion.HURT, self._c.source.world.player.position.x - victim.position.x)
        return act

    def _show_death(self, victim: Entity, spot: Anchor) -> None:
        visual = self._c.visuals.get(victim.eid)
        if visual is not None and victim is self._c.source.world.player:
            visual.act.start(Motion.FALL)
        c, look = self._c, self._c.effects.rng.randrange(DEATH_LOOKS)
        mirrored = c.effects.rng.random() < 0.5
        c.stage.bleed(
            f"{GORE_DEATH}_{look}", spot, self.blood_of(victim), victim.eid, mirrored
        )
        c.effects.burst(spot.x, spot.y, DEATH_SPARK, 12, 140, size=2, life=0.5)
        c.effects.burst(spot.x, spot.y, GREY, 6, 40, size=5, life=1.0, style=SMOKE)
        c.effects.flash(spot.x, spot.y, DEATH_FLASH, 3.5, 0.3)
        c.impact.add_shake(0.35)
        c.impact.freeze(0.09)

    def on_cleave(self, event: CleaveSwungEvent) -> None:
        self._c.impact.add_shake(0.2)
