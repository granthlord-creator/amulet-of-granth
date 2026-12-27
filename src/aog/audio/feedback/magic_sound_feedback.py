"""
Classes or Structs:
    MagicSoundFeedback: Plays shrieks, fog, teleports, level-ups, stairs, rewinds and victory.

Purpose:
    This module voices the big, rare moments of a run.
    Levelling up and winning get a lute flourish, and taking the stairs echoes down a stairwell.
    Rewinding time plays a bell backwards, the signature sound of the game's core mechanic.

Description:
    MagicSoundFeedback implements the Observer pattern by subscribing to magic and time events on
    the EventBus.
    Most of these sounds are not positional, because they are about the player.
    It only reads the world and runs on the main thread.
"""

from __future__ import annotations

from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.events.floor_changed_event import FloorChangedEvent
from aog.events.fog_released_event import FogReleasedEvent
from aog.events.game_won_event import GameWonEvent
from aog.events.level_gained_event import LevelGainedEvent
from aog.events.noise_shrieked_event import NoiseShriekedEvent
from aog.events.time_rewound_event import TimeRewoundEvent


class MagicSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(NoiseShriekedEvent, self.on_shriek),
            bus.subscribe(FogReleasedEvent, self.on_fog),
            bus.subscribe(EntityTeleportedEvent, self.on_teleport),
            bus.subscribe(LevelGainedEvent, self.on_level),
            bus.subscribe(GameWonEvent, self.on_won),
            bus.subscribe(FloorChangedEvent, self.on_floor),
            bus.subscribe(TimeRewoundEvent, self.on_rewind),
        ]

    def on_shriek(self, event: NoiseShriekedEvent) -> None:
        self._c.play_at(SoundCue.SHRIEK, event.eid)

    def on_fog(self, event: FogReleasedEvent) -> None:
        self._c.play_at(SoundCue.FOG, event.eid)

    def on_teleport(self, event: EntityTeleportedEvent) -> None:
        self._c.play(SoundCue.TELEPORT)

    def on_level(self, event: LevelGainedEvent) -> None:
        self._c.play(SoundCue.LEVEL_UP)

    def on_won(self, event: GameWonEvent) -> None:
        self._c.play(SoundCue.VICTORY)

    def on_floor(self, event: FloorChangedEvent) -> None:
        self._c.play(SoundCue.STAIRS)

    def on_rewind(self, event: TimeRewoundEvent) -> None:
        self._c.play(SoundCue.REWIND, 0.7)
