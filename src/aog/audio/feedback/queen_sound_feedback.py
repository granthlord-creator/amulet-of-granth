"""
Classes or Structs:
    QueenSoundFeedback: Plays the sounds of Queen Ossaria and her coffins.

Purpose:
    This module lets the hero hear what the Queen is doing.
    Her marked attacks and her barrier each sound different.
    Cracking stone tells that a coffin is giving way.

Description:
    QueenSoundFeedback implements the Observer pattern by subscribing to two events.
    CUES maps each act to a cue, and her burial has none because her death is heard already.
    It only starts sounds and never changes the world.
"""

from __future__ import annotations

from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.events.coffin_struck_event import CoffinStruckEvent
from aog.events.queen_acted_event import QueenActedEvent
from aog.systems.court.constants import (
    BARRIER_ACT,
    HANDS_ZONE,
    SWEEP_ZONE,
    UNVEIL_ACT,
    VEIL_ZONE,
)

CUES = {
    SWEEP_ZONE: SoundCue.CLEAVE,
    HANDS_ZONE: SoundCue.DEATH_BONES,
    VEIL_ZONE: SoundCue.SHRIEK,
    BARRIER_ACT: SoundCue.ENCHANT,
    UNVEIL_ACT: SoundCue.STATUS_BAD,
}


class QueenSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(QueenActedEvent, self.on_act),
            bus.subscribe(CoffinStruckEvent, self.on_coffin),
        ]

    def on_act(self, event: QueenActedEvent) -> None:
        cue = CUES.get(event.act)
        if cue is not None:
            self._c.play_at(cue, event.eid)

    def on_coffin(self, event: CoffinStruckEvent) -> None:
        cue = SoundCue.DEATH_BONES if event.broken else SoundCue.HIT_BLUNT
        self._c.play_at_tile(cue, event.x, event.y)
