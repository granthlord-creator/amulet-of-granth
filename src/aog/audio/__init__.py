"""
Classes or Structs:
    None

Purpose:
    This package gives The Amulet of Granth its sound effects and music.
    Most sounds are recordings, and the rest and all music are synthesized in code at start-up.
    Game code only names what happened, such as a blade hit, and this package does the rest.

Description:
    The AudioServiceFactory builds an AudioService Facade over pygame's mixer, or a silent Null
    Object.
    Recipes and instruments are numpy Strategies rendered on worker threads by the render jobs.
    Feedback Observers turn EventBus events into cues, and the MusicDirector picks each floor's
    track.
"""

from __future__ import annotations

from aog.audio.audio_protocol import AudioProtocol
from aog.audio.audio_service import AudioService
from aog.audio.audio_service_factory import AudioServiceFactory
from aog.audio.music_track import MusicTrack
from aog.audio.null_audio_service import NullAudioService
from aog.audio.sound_cue import SoundCue

__all__ = [
    "AudioProtocol",
    "AudioService",
    "AudioServiceFactory",
    "MusicTrack",
    "NullAudioService",
    "SoundCue",
]
