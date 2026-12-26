"""
Classes or Structs:
    MusicTrack: Names every piece of background music the game can play.

Purpose:
    This module gives music tracks stable names instead of loose strings.
    The music director asks for a track and the audio service looks it up by this name.
    Adding a new floor theme starts with a new member here, in order from calm to boss.

Description:
    MusicTrack is a plain Enum whose values double as job and log keys.
    The TrackRegistry maps each member to the score builder that writes it.
    Members are immutable, so they are safe to pass between threads.
"""

from __future__ import annotations

from enum import Enum


class MusicTrack(Enum):
    ASHEN_HALLS = "ashen_halls"
    ASHEN_UNEASE = "ashen_unease"
    ASHEN_DREAD = "ashen_dread"
    ASHEN_BOSS = "ashen_boss"
    CRYPT_PROCESSION = "crypt_procession"
    CRYPT_VIGIL = "crypt_vigil"
    CRYPT_HALL = "crypt_hall"
