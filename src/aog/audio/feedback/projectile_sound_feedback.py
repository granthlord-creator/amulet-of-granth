"""
Classes or Structs:
    ProjectileSoundFeedback: Sound Observer for shots, spell impacts and new ground zones.

Purpose:
    This module makes a launched projectile audible so an incoming shot is not silent.
    Impacts and lingering zones get their own sounds at the tile where they happen.
    Distant sounds are quieter because SoundContext attenuates by distance.

Description:
    ProjectileSoundFeedback is an Observer subscribed to projectile and zone events.
    It reuses existing SoundCue recipes so no new synthesis is needed.
    Playback is handed to the audio service, which mixes on its own thread.
"""

from __future__ import annotations

from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.core.types import Point
from aog.events.bomb_exploded_event import BombExplodedEvent
from aog.events.echo_burst_event import EchoBurstEvent
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.events.projectile_launched_event import ProjectileLaunchedEvent
from aog.events.zone_created_event import ZoneCreatedEvent
from aog.rendering.projectile_art import from_a_bow
from aog.rendering.puppets.constants import BOW_LEAD
from aog.systems.champions.constants import BURST_ZONE
from aog.systems.crafts.constants import PLAIN_ZONES

LAUNCH_VOLUME = 0.6
WALL_VOLUME = 0.4
BOMB_VOLUME = 0.7


class ProjectileSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        # Where arrows wait on a string for the next turn.
        self._drawn: dict[int, Point] = {}
        self.subscriptions = [
            bus.subscribe(ProjectileLaunchedEvent, self.on_launch),
            bus.subscribe(ProjectileImpactedEvent, self.on_impact),
            bus.subscribe(ZoneCreatedEvent, self.on_zone),
            bus.subscribe(BombExplodedEvent, self.on_bomb),
            bus.subscribe(EchoBurstEvent, self.on_bomb),
        ]

    def on_launch(self, event: ProjectileLaunchedEvent) -> None:
        if not from_a_bow(event.payload_key, event.spell):
            self._c.play_at_tile(SoundCue.MISS, event.x, event.y, LAUNCH_VOLUME)
            return
        self._c.play_at_tile(SoundCue.DRAW_BOW, event.x, event.y)
        if any(s.pid == event.pid and s.held for s in self._c.source.world.projectiles):
            self._drawn[event.pid] = (event.x, event.y)
        else:
            self._c.later(BOW_LEAD, lambda: self._loose(event.x, event.y))

    def _loose(self, x: int, y: int) -> None:
        self._c.play_at_tile(SoundCue.LOOSE_BOW, x, y)

    def on_impact(self, event: ProjectileImpactedEvent) -> None:
        if event.pid in self._drawn:
            self._loose(*self._drawn.pop(event.pid))
        if event.target_eid < 0:
            self._c.play_at_tile(SoundCue.DODGE, event.x, event.y, WALL_VOLUME)

    def on_bomb(self, event: BombExplodedEvent | EchoBurstEvent) -> None:
        self._c.play_at_tile(SoundCue.HIT_BLUNT, event.x, event.y)
        self._c.play_at_tile(SoundCue.CRIT_GORE, event.x, event.y, BOMB_VOLUME)

    def on_zone(self, event: ZoneCreatedEvent) -> None:
        if event.tiles and event.effect_key != BURST_ZONE:
            x, y = event.tiles[len(event.tiles) // 2]
            cue = SoundCue.DODGE if event.effect_key in PLAIN_ZONES else SoundCue.ELEMENT_PROC
            self._c.play_at_tile(cue, x, y)
