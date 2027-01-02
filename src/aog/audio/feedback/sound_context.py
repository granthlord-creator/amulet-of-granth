"""
Classes or Structs:
    SoundContext: What every sound feedback class needs: the world and the audio service.

Purpose:
    This module places sounds in the stereo field around the player.
    A goblin dying to the left is heard on the left, and distant noises are quieter.
    Feedback classes share it so positional audio behaves the same everywhere.

Description:
    SoundContext is a slotted dataclass holding a WorldSourceProtocol and an AudioProtocol.
    The play_at method pans by the tile offset from the player and fades with distance.
    It runs on the main thread and only reads the world.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from aog.audio.audio_protocol import AudioProtocol
from aog.audio.constants import FALLOFF_PER_TILE, MIN_DISTANCE_VOLUME, PAN_TILES
from aog.audio.sound_cue import SoundCue
from aog.ecs.entity import Entity
from aog.effects.world_source_protocol import WorldSourceProtocol


@dataclass(slots=True)
class SoundContext:
    source: WorldSourceProtocol
    audio: AudioProtocol
    # Runs something after this many seconds of animation, or at once without any.
    later: Callable[[float, Callable[[], None]], None] = lambda _, action: action()

    def entity(self, eid: int) -> Entity:
        return self.source.world.entity(eid)

    def play(self, cue: SoundCue, volume: float = 1.0) -> None:
        self.audio.play(cue, volume, 0.0)

    def play_at(self, cue: SoundCue, eid: int, volume: float = 1.0) -> None:
        position = self.entity(eid).position
        self.play_at_tile(cue, position.x, position.y, volume)

    def play_at_tile(self, cue: SoundCue, x: int, y: int, volume: float = 1.0) -> None:
        player = self.source.world.player.position
        dx, dy = x - player.x, y - player.y
        distance = max(abs(dx), abs(dy))
        fade = max(MIN_DISTANCE_VOLUME, 1.0 - distance * FALLOFF_PER_TILE)
        pan = max(-1.0, min(1.0, dx / PAN_TILES))
        self.audio.play(cue, volume * fade, pan)
