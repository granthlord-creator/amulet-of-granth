"""
Classes or Structs:
    CryptSoundFeedback: Plays the handbell, breaking bones and heavy coffin lids.

Purpose:
    This module gives the special turns of the Crypts their sounds.
    The handbell can be heard from another room, which warns of bodies getting up there.
    Other sounds stay short, because they come from the player's own hands.

Description:
    CryptSoundFeedback implements the Observer pattern by subscribing to three events.
    It asks the SoundContext to place each sound where it happened.
    It never changes the game, so it can be skipped while turns are simulated.
"""

from __future__ import annotations

from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.events.coffin_opened_event import CoffinOpenedEvent
from aog.events.monster_tolled_event import MonsterTolledEvent
from aog.events.remains_smashed_event import RemainsSmashedEvent


class CryptSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(MonsterTolledEvent, self.on_toll),
            bus.subscribe(RemainsSmashedEvent, self.on_smash),
            bus.subscribe(CoffinOpenedEvent, self.on_open),
        ]

    def on_toll(self, event: MonsterTolledEvent) -> None:
        monster = self._c.entity(event.eid).monster
        royal = monster is not None and monster.court is not None
        self._c.play_at(SoundCue.GREAT_BELL if royal else SoundCue.HANDBELL, event.eid)

    def on_smash(self, event: RemainsSmashedEvent) -> None:
        self._c.play_at_tile(SoundCue.DEATH_BONES, event.x, event.y, 0.8)

    def on_open(self, event: CoffinOpenedEvent) -> None:
        self._c.play_at_tile(SoundCue.DROP_BLUNT, event.x, event.y, 0.8)
