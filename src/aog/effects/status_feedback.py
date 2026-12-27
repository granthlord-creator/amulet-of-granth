"""
Classes or Structs:
    StatusFeedback: Shows poison and bleed ticks, new statuses, healing and monsters noticing you.

Purpose:
    This module makes slow effects such as poison and bleeding easy to notice.
    Each tick pops a coloured number, and each new status a burst of fitting particles.
    Monsters that spot you get a gold exclamation mark.

Description:
    StatusFeedback implements the Observer pattern by subscribing to status events on the EventBus.
    The burst of a status comes from the table in status_looks.
    It only touches visual state on the main thread, never the simulation.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.ecs.entity import Entity
from aog.effects.constants import BLEED_COLOR, HEAL_FLASH, POISON_COLOR, THORNS_COLOR
from aog.effects.feedback_context import FeedbackContext
from aog.effects.status_looks import STATUS_WORDS, look_of
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.monster_called_event import MonsterCalledEvent
from aog.events.monster_calling_event import MonsterCallingEvent
from aog.events.monster_drummed_event import MonsterDrummedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.events.monster_spoke_event import MonsterSpokeEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.rendering.constants import GOLD, GREEN, RED, WHITE

AFTER_BLOW = 0.3
CALLS = {"bark": ("GRRR...", "WOOF!"), "howl": ("GRRR...", "AWOOO!")}
TICK_COLORS = {"poison": POISON_COLOR, "thorns": THORNS_COLOR, "blood": BLEED_COLOR}
TICK_COLORS |= {"holy": GOLD, "blade_poison": POISON_COLOR, "venom": POISON_COLOR}
TICK_COLORS |= {"acid": (170, 230, 60)}
BURST_SPEED, BURST_LIFE = 130, 0.55


class StatusFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(DamageTickedEvent, self.on_tick),
            bus.subscribe(StatusAppliedEvent, self.on_status),
            bus.subscribe(EntityHealedEvent, self.on_heal),
            bus.subscribe(MonsterNoticedEvent, self.on_notice),
            bus.subscribe(MonsterCallingEvent, self.on_calling),
            bus.subscribe(MonsterCalledEvent, self.on_called),
            bus.subscribe(MonsterSpokeEvent, self.on_spoke),
            bus.subscribe(MonsterDrummedEvent, self.on_drummed),
        ]

    def on_tick(self, event: DamageTickedEvent) -> None:
        """A wound that aches in the same action as the blow shows just after it."""
        blow = self._c.stage.notes.arrivals.get(event.eid)
        spot, victim = self._c.center(event.eid), self._c.entity(event.eid)
        wait = blow + AFTER_BLOW if blow is not None else 0.0
        self._c.stage.later(wait, lambda: self._show_tick(event, spot, victim))

    def _show_tick(
        self, event: DamageTickedEvent, spot: tuple[float, float], victim: Entity
    ) -> None:
        cx, cy = spot
        color = TICK_COLORS.get(event.source, BLEED_COLOR)
        fx = self._c.effects
        fx.burst(cx, cy, color, 8, 90, size=2, life=0.5)
        fx.text(cx + fx.rng.uniform(-8, 8), cy - 10, str(event.amount), color, 26, 0.8)
        if victim.is_player and not victim.is_echo:
            self._c.impact.hurt = max(self._c.impact.hurt, 0.2)

    def on_status(self, event: StatusAppliedEvent) -> None:
        wait, status = self._c.stage.notes.wait(event.eid), event.status
        self._c.stage.later(wait, lambda: self._show_status(event.eid, status))

    def _show_status(self, eid: int, status: str) -> None:
        """A burst that fits the status, once per creature and action."""
        c, look = self._c, look_of(status)
        cx, cy = c.center(eid)
        if status in STATUS_WORDS:
            c.effects.text(cx, cy - 36, *STATUS_WORDS[status], 22, 1.0)
        if not c.seen(c.anchor(eid).tile):
            return
        c.effects.burst(
            cx, cy, look.color, look.count, BURST_SPEED, life=BURST_LIFE, style=look.style, spread=8
        )
        visual = c.visuals.get(eid)
        if look.jolt and visual is not None:
            visual.jolt()

    def on_heal(self, event: EntityHealedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.rising(cx, cy, GREEN, 20)
        self._c.effects.flash(cx, cy, HEAL_FLASH, 3.5, 0.5)
        self._c.effects.text(cx, cy - 18, f"+{event.amount}", GREEN, 34)

    def on_notice(self, event: MonsterNoticedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.text(cx, cy - 24, "!", GOLD, 34, 0.6)

    def on_calling(self, event: MonsterCallingEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.text(cx, cy - 36, CALLS[self._voice(event.eid)][0], GOLD, 24, 1.0)

    def on_called(self, event: MonsterCalledEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.text(cx, cy - 36, CALLS[self._voice(event.eid)][1], RED, 34, 1.0)

    def _voice(self, eid: int) -> str:
        monster = self._c.entity(eid).monster
        assert monster is not None
        return self._c.source.world.content.monsters[monster.kind].call

    def on_spoke(self, event: MonsterSpokeEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.text(cx, cy - 30, event.text, WHITE, 22, 2.2)

    def on_drummed(self, event: MonsterDrummedEvent) -> None:
        self._c.effects.ring(*self._c.center(event.eid))
