"""
Classes or Structs:
    ChampionSoundFeedback: Plays the sounds of powers that answer a Champion's death.

Purpose:
    This module makes a Champion's death heard when it is not over yet.
    Swelling remains warn the player to step away, and the burst says that it is safe again.
    A Timeworn Champion turns time back with the same chime as the hero's own rewind.

Description:
    ChampionSoundFeedback implements the Observer pattern by subscribing to the EventBus.
    ProjectileSoundFeedback and StatusSoundFeedback leave these zones and statuses to it.
    Sounds are placed at their tile, so SoundContext makes distant ones quieter.
"""

from __future__ import annotations

from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.events.remains_burst_event import RemainsBurstEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.events.zone_created_event import ZoneCreatedEvent
from aog.systems.champions.constants import BURST_ZONE

TOOK_BACK = "took_back"


class ChampionSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(ZoneCreatedEvent, self.on_zone),
            bus.subscribe(RemainsBurstEvent, self.on_burst),
            bus.subscribe(StatusAppliedEvent, self.on_status),
        ]

    def on_zone(self, event: ZoneCreatedEvent) -> None:
        if event.effect_key == BURST_ZONE and event.tiles:
            self._c.play_at_tile(SoundCue.REMAINS_SWELL, *event.tiles[len(event.tiles) // 2])

    def on_burst(self, event: RemainsBurstEvent) -> None:
        self._c.play_at_tile(SoundCue.REMAINS_BURST, event.x, event.y)

    def on_status(self, event: StatusAppliedEvent) -> None:
        if event.status == TOOK_BACK:
            self._c.play_at(SoundCue.REWIND, event.eid)
