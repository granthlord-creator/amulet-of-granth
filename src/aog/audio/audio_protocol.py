"""
Classes or Structs:
    AudioProtocol: The interface every screen and feedback class uses to make sound.

Purpose:
    This module lets game code play sounds without knowing whether audio really works.
    A machine with no sound device, or an automated test, gets a silent stand-in.
    Feedback classes depend on this small interface rather than on pygame's mixer.

Description:
    AudioProtocol is a typing Protocol implemented by AudioService and NullAudioService.
    The play method takes a cue, a volume and a stereo pan, and play_music swaps the looping track.
    All methods are called on the main thread only.
"""

from __future__ import annotations

from typing import Protocol

from aog.audio.music_track import MusicTrack
from aog.audio.sound_cue import SoundCue


class AudioProtocol(Protocol):
    def play(self, cue: SoundCue, volume: float = 1.0, pan: float = 0.0) -> None: ...

    def play_music(self, track: MusicTrack | None) -> None: ...

    def set_volumes(self, music: float, effects: float, buttons: float) -> None: ...

    def update(self, dt: float) -> None: ...

    def shutdown(self) -> None: ...
