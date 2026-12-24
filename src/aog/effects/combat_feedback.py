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
from aog.core.types import Color
from aog.ecs.entity import Entity
from aog.effects.constants import (
    CLEAVE_COLOR,
    CRIT_FLASH,
    DEATH_FLASH,
    DEATH_SPARK,
    PLAYER_BLOOD,
    SPARK,
)
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import MAGIC, SMOKE, SPARK_STREAK
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.cleave_swung_event import CleaveSwungEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.rendering.constants import CYAN, GOLD, GREY, PURPLE, RED, WHITE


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
        c = self._c
        attacker, defender = c.entity(event.attacker), c.entity(event.defender)
        dx = defender.position.x - attacker.position.x
        dy = defender.position.y - attacker.position.y
        length = math.hypot(dx, dy) or 1
        dx, dy = dx / length, dy / length
        lunge, knock = c.visuals.get(event.attacker), c.visuals.get(event.defender)
        if lunge is not None:
            lunge.push(dx, dy, 12)
        if knock is not None:
            knock.push(dx, dy, 10 if event.crit else 6)
            knock.flash = 0.14
        cx, cy = c.center(event.defender)
        fx = c.effects
        fx.burst(
            cx,
            cy,
            self.blood_of(defender),
            22 if event.crit else 11,
            260 if event.crit else 180,
            dx,
            dy,
        )
        fx.burst(cx, cy, SPARK, 5, 320, dx, dy, size=2, life=0.18, style=SPARK_STREAK)
        color = RED if defender.is_player else (GOLD if event.crit else WHITE)
        label = f"{event.damage}!" if event.crit else str(event.damage)
        if defender.is_echo:
            color = CYAN
        if not event.damage:
            label, color = "absorbed", CYAN
        fx.text(cx + fx.rng.uniform(-6, 6), cy - 14, label, color, 48 if event.crit else 34)
        if event.crit:
            fx.flash(cx, cy, CRIT_FLASH, 4.0, 0.22)
        if event.elemental:
            fx.burst(cx, cy, PURPLE, 8, 140, dx, dy, size=2, life=0.4, style=MAGIC)
            fx.text(cx + 18, cy - 30, f"+{event.elemental}", PURPLE, 22, 0.7)
        if defender.is_echo:
            return
        if attacker.is_player:
            c.impact.freeze(0.11 if event.crit else 0.06)
            c.impact.add_shake(0.55 if event.crit else 0.28)
        else:
            c.impact.add_shake(0.35)
            c.impact.hurt = 0.35 if event.damage else c.impact.hurt

    def on_miss(self, event: AttackMissedEvent) -> None:
        defender = self._c.entity(event.defender)
        cx, cy = self._c.center(event.defender)
        label, color = ("dodge!", CYAN) if defender.is_player else ("miss", GREY)
        self._c.effects.text(cx, cy - 14, label, color, 26)

    def on_death(self, event: EntityDiedEvent) -> None:
        c = self._c
        cx, cy = c.center(event.eid)
        blood = self.blood_of(c.entity(event.eid))
        c.effects.burst(cx, cy, blood, 34, 260, size=4, life=0.8)
        c.effects.burst(cx, cy, DEATH_SPARK, 12, 140, size=2, life=0.5)
        c.effects.burst(cx, cy, GREY, 6, 40, size=5, life=1.0, style=SMOKE)
        c.effects.flash(cx, cy, DEATH_FLASH, 3.5, 0.3)
        c.effects.ring(cx, cy, 0.25)
        c.effects.decals[event.eid] = (cx, cy, blood)
        c.impact.add_shake(0.35)
        c.impact.freeze(0.09)

    def on_cleave(self, event: CleaveSwungEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.ring(cx, cy, 0.3)
        self._c.effects.radial(cx, cy, CLEAVE_COLOR, 24, 20, 220, 0.22)
        self._c.impact.add_shake(0.2)
