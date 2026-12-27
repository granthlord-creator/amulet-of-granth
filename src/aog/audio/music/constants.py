"""
Classes or Structs:
    None

Purpose:
    This module names the voices of the band and the renderer's mastering settings.
    Scores and the renderer must agree on voice names, so they are written once here.
    Mastering levels are kept together so the music's loudness is easy to tune.

Description:
    The voice names are plain strings stored in each NoteEvent.
    TAIL_SECONDS is how long notes and reverb may ring past the loop end before wrapping.
    MASTER_PEAK is the final level, and MASTER_DRIVE is the default warmth, raised by louder scores.
"""

from __future__ import annotations

LUTE = "lute"
DRONE = "drone"
RECORDER = "recorder"
DRUM = "drum"
WIND = "wind"
STRINGS = "strings"
SHIVER = "shiver"
CHOIR = "choir"
GLASS = "glass"
ORGAN = "organ"
BELL = "bell"

TAIL_SECONDS = 10.0
HALL_SECONDS = 4.5
MASTER_PEAK = 0.8
MASTER_DRIVE = 1.3
