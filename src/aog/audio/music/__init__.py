"""
Classes or Structs:
    None

Purpose:
    This package composes and synthesizes the game's background music.
    Scores are written as note lists, and instruments turn each note into sound.
    The renderer mixes everything into a seamless loop for one floor.

Description:
    Scores are Builders that return a frozen MusicScore, and instruments are Strategies.
    MusicRenderer places each note, sends the mix through a hall reverb and wraps the tail into the
    head.
    Rendering is pure numpy code that the RenderMusicJob runs on a worker thread.
"""

from __future__ import annotations

from aog.audio.music.music_renderer import MusicRenderer
from aog.audio.music.music_score import MusicScore
from aog.audio.music.note_event import NoteEvent
from aog.audio.music.track_registry import TrackRegistry

__all__ = ["MusicRenderer", "MusicScore", "NoteEvent", "TrackRegistry"]
