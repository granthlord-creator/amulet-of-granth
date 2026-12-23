"""
Classes or Structs:
    NullAudioService: Silent audio service used when there is no sound device or during tests.

Purpose:
    This module keeps the game running when audio cannot start.
    Headless servers, smoke tests and machines without speakers would otherwise crash or stall.
    It also spares automated tests the seconds spent synthesizing audio.

Description:
    NullAudioService implements the Null Object pattern on top of AudioProtocol.
    Every method accepts its arguments and does nothing.
    It records the last requested music track so tests can check what would be playing.
"""

from __future__ import annotations

from aog.audio.music_track import MusicTrack
from aog.audio.sound_cue import SoundCue


class NullAudioService:
    def __init__(self) -> None:
        self.music: MusicTrack | None = None
        self.played: list[SoundCue] = []
        self.volumes = (1.0, 1.0, 1.0)

    def play(self, cue: SoundCue, volume: float = 1.0, pan: float = 0.0) -> None:
        self.played.append(cue)

    def play_music(self, track: MusicTrack | None) -> None:
        self.music = track

    def set_volumes(self, music: float, effects: float, buttons: float) -> None:
        self.volumes = (music, effects, buttons)

    def update(self, dt: float) -> None:
        return None

    def shutdown(self) -> None:
        return None
