"""
Classes or Structs:
    StatusSoundFeedback: Plays the sounds of poison, bleeding, thorns, buffs, healing and alerts.

Purpose:
    This module lets the player hear what is happening to their body between blows.
    Poison bubbles, wounds drip, buffs sparkle and curses throb.
    A low bowed string warns that an enemy has just spotted the player.

Description:
    StatusSoundFeedback implements the Observer pattern by subscribing to status events on the
    EventBus.
    Damage ticks are chosen by their source, and statuses split into harmful and helpful ones, some
    of them harmful only on the hero.
    Frequent cues such as healing and alerts are throttled by the audio service.
"""

from __future__ import annotations

from aog.audio.feedback.champion_sound_feedback import TOOK_BACK
from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.monster_called_event import MonsterCalledEvent
from aog.events.monster_calling_event import MonsterCallingEvent
from aog.events.monster_drummed_event import MonsterDrummedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.events.status_applied_event import StatusAppliedEvent

TICK_CUES = {
    "poison": SoundCue.POISON_TICK,
    "bleed": SoundCue.BLEED_TICK,
    "thorns": SoundCue.THORNS,
    "blade_poison": SoundCue.POISON_TICK,
    "blood_curse": SoundCue.BLEED_TICK,
}
HARMFUL = frozenset({"poison", "bleed", "fizzle", "weakened"})
HARMFUL |= {"sand_stolen", "risen", "bell_raised"}
# Good news on an enemy, but bad news on the hero.
HERO_HARMFUL = frozenset({"sloth", "rooted", "impatient"})
# A god who scolds or strikes.
ANGER = ("scolded_", "wrath_")
HERO_HARMFUL |= {"burn", "rot", "venom", "poison_dot", "blood"}


class StatusSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(DamageTickedEvent, self.on_tick),
            bus.subscribe(StatusAppliedEvent, self.on_status),
            bus.subscribe(EntityHealedEvent, self.on_heal),
            bus.subscribe(MonsterNoticedEvent, self.on_notice),
            bus.subscribe(MonsterCallingEvent, self.on_calling),
            bus.subscribe(MonsterCalledEvent, self.on_called),
            bus.subscribe(MonsterDrummedEvent, self.on_drummed),
        ]

    def on_tick(self, event: DamageTickedEvent) -> None:
        cue = TICK_CUES.get(event.source)
        if cue is not None:
            self._c.play_at(cue, event.eid)

    def on_status(self, event: StatusAppliedEvent) -> None:
        if event.status == TOOK_BACK:
            return
        harmful = event.status in HARMFUL or event.status.startswith(ANGER)
        if event.status in HERO_HARMFUL:
            harmful = self._c.entity(event.eid).is_player
        cue = SoundCue.STATUS_BAD if harmful else SoundCue.STATUS_BUFF
        self._c.play_at(cue, event.eid)

    def on_heal(self, event: EntityHealedEvent) -> None:
        self._c.play_at(SoundCue.HEAL, event.eid, 0.8)

    def on_notice(self, event: MonsterNoticedEvent) -> None:
        self._c.play_at(SoundCue.NOTICE, event.eid)

    def on_calling(self, event: MonsterCallingEvent) -> None:
        self._c.play_at(SoundCue.STATUS_BAD, event.eid)

    def on_called(self, event: MonsterCalledEvent) -> None:
        self._c.play_at(SoundCue.HIT_BITE, event.eid)

    def on_drummed(self, event: MonsterDrummedEvent) -> None:
        self._c.play_at(SoundCue.HIT_BLUNT, event.eid, 0.7)
