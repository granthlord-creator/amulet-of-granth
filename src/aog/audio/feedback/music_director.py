"""
Classes or Structs:
    MusicDirector: Chooses the background music for the floor the player is on.

Purpose:
    This module keeps the music in step with where the player is.
    Walking down the stairs, rewinding back up them or loading a save all change the floor.
    Checking the floor every frame covers all of those cases with one simple rule.

Description:
    MusicDirector is a small State-watching Observer that compares the current floor each frame.
    When the floor changes it asks the FloorMusicSelector for a track and the audio service fades.
    Floors that share a track keep it playing, and stop silences it when the run's screen closes.
"""

from __future__ import annotations

from aog.audio.audio_protocol import AudioProtocol
from aog.audio.feedback.floor_music_selector import FloorMusicSelector


class MusicDirector:
    def __init__(self, audio: AudioProtocol, selector: FloorMusicSelector) -> None:
        self._audio = audio
        self._selector = selector
        self._floor: int | None = None

    def update(self, floor: int) -> None:
        if floor == self._floor:
            return
        self._floor = floor
        self._audio.play_music(self._selector.track(floor))

    def stop(self) -> None:
        self._floor = None
        self._audio.play_music(None)
