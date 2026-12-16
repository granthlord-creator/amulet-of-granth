"""
Classes or Structs:
    MusicTrack: Names every piece of background music the game can play.

Purpose:
    This module gives music tracks stable names instead of loose strings.
    The music director asks for a track and the audio service looks it up by this name.
    Adding a new floor theme starts with a new member here.

Description:
    MusicTrack is a plain Enum whose values double as job and log keys.
    The TrackRegistry maps each member to the score builder that writes it.
    Members are immutable, so they are safe to pass between threads.
"""

from __future__ import annotations

from enum import Enum


class MusicTrack(Enum):
    ASHEN_HALLS = "ashen_halls"
