"""
Classes or Structs:
    None

Purpose:
    This package holds the written scores of the game's music, one module per piece.
    Each score is composed by hand in code, note by note.
    Keeping scores apart from instruments lets new floors get new music easily.

Description:
    Every score module exposes a Builder class with a build method returning a MusicScore.
    Builders take a seed for small human touches such as timing and velocity drift.
    The TrackRegistry maps each MusicTrack to its Builder.
"""

from __future__ import annotations
