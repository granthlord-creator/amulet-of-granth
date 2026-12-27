"""
Classes or Structs:
    StatusFeedback: Shows poison and bleed ticks, new statuses, healing and monsters noticing you.

Purpose:
    This module makes slow effects such as poison and bleeding easy to notice.
    Each tick pops a coloured number, and each new status shows a short label.
    Monsters that spot you get a gold exclamation mark.

Description:
    StatusFeedback implements the Observer pattern by subscribing to status events on the EventBus.
    Label colours come from a small table keyed by the status name.
    It only touches visual state on the main thread, never the simulation.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.core.types import Color
from aog.ecs.entity import Entity
from aog.effects.constants import BLEED_COLOR, HEAL_FLASH, POISON_COLOR, THORNS_COLOR
from aog.effects.feedback_context import FeedbackContext
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.monster_called_event import MonsterCalledEvent
from aog.events.monster_calling_event import MonsterCallingEvent
from aog.events.monster_drummed_event import MonsterDrummedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.events.monster_spoke_event import MonsterSpokeEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.rendering.constants import CYAN, GOLD, GREEN, GREY, PURPLE, RED, WHITE
from aog.systems.constants import BUFFS

AFTER_BLOW = 0.3
CALLS = {"bark": ("GRRR...", "WOOF!"), "howl": ("GRRR...", "AWOOO!")}
TICK_COLORS = {"poison": POISON_COLOR, "thorns": THORNS_COLOR, "blood": BLEED_COLOR}
TICK_COLORS |= {"holy": GOLD, "blade_poison": POISON_COLOR, "venom": POISON_COLOR}
TICK_COLORS |= {"acid": (170, 230, 60)}
STATUS_LABELS = {
    "poison": ("POISONED", POISON_COLOR),
    "bleed": ("BLEEDING", BLEED_COLOR),
    "haste": ("HASTE!", CYAN),
    "sloth": ("SLOWED", GREY),
    "might": ("MIGHT!", GOLD),
    "stoneskin": ("STONESKIN!", (190, 190, 200)),
    "hidden": ("HIDDEN", GREY),
    "ward": ("SHIELD!", CYAN),
    "fizzle": ("FIZZLE!", GREY),
    "ambush": ("AMBUSH!", PURPLE),
    "poisoned_blade": ("POISON BLADE", POISON_COLOR),
    "blade_poison": ("POISONED!", POISON_COLOR),
    "rampage": ("RAMPAGE!", RED),
    "shrug_off": ("SHRUGGED OFF!", GOLD),
    "goaded": ("GOADED!", RED),
    "blinded": ("BLINDED!", GOLD),
    "terrified": ("TERRIFIED!", PURPLE),
    "mutagen": ("MUTATED!", GREEN),
    "pressured": ("TURNED!", PURPLE),
    "chained": ("CHAINED!", GOLD),
    "shield_of_faith": ("SHIELD OF FAITH!", GOLD),
    "faith_held": ("HELD BACK!", GOLD),
    "brace_firm": ("BRACED", (190, 190, 200)),
    "opening_blow": ("SWITCH!", GOLD),
    "flowing_water": ("FLOWING WATER", CYAN),
    "blood_curse": ("CURSED!", PURPLE),
    "retribution": ("RETRIBUTION!", GOLD),
    "petrified": ("STONE!", (170, 170, 180)),
    "melted": ("ARMOUR MELTS!", GREEN),
    "sundered": ("ARMOUR BREAKS!", GOLD),
    "disarmed": ("DISARMED!", CYAN),
    "zwerchhau": ("ZWERCHHAU!", GOLD),
    "decoyed": ("FOOLED!", GOLD),
    "shocked": ("SHOCKED!", GOLD),
    "absorb": ("ABSORBING", PURPLE),
    "absorbed": ("ABSORBED!", PURPLE),
    "fleeing": ("FLEES!", GOLD),
    "fear": ("AFRAID!", GOLD),
    "shielded": ("BLOCKED", GREY),
    "split": ("SPLITS!", GREEN),
    "off_balance": ("OFF BALANCE!", GOLD),
    "collapsed": ("FALLS APART!", GREY),
    "risen": ("RISES AGAIN!", RED),
    "drumming": ("DRUMS!", GOLD),
    "bell_raised": ("RAISES ITS BELL!", GOLD),
    "stolen": ("STOLEN!", RED),
    "sand_stolen": ("SAND STOLEN!", GOLD),
    "sheltered": ("SHELTERED", CYAN),
    "took_back": ("TIME TURNS BACK!", CYAN),
    "weakened": ("WEAKENED!", PURPLE),
    "escaped": ("ESCAPED!", RED),
    "hex": ("HEXED!", PURPLE),
    "stunned": ("STUNNED!", GOLD),
    "burn": ("BURNING!", (255, 140, 60)),
    "poison_dot": ("POISONED", POISON_COLOR),
    "venom": ("VENOM", POISON_COLOR),
    "rot": ("ROTTING", POISON_COLOR),
    "blood": ("BLEEDING", BLEED_COLOR),
    "slowed": ("SLOWED", GREY),
    "frozen": ("FROZEN!", CYAN),
    "rooted": ("ROOTED!", GREY),
    "hasted": ("HASTE!", CYAN),
}


def status_label(status: str) -> tuple[str, Color]:
    """The words floating over a creature; unlisted buffs use their display name."""
    spec = BUFFS.get(status)
    name = spec.display_name if spec is not None else status.replace("_", " ")
    return STATUS_LABELS.get(status, (f"{name.upper()}!", WHITE))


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
        cx, cy = self._c.center(event.eid)
        label, color = status_label(event.status)
        wait = self._c.stage.notes.wait(event.eid)
        self._c.stage.later(
            wait, lambda: self._c.effects.text(cx, cy - 36, label, color, 22, 1.0)
        )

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
