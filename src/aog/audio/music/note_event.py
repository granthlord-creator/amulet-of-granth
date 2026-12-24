"""
Classes or Structs:
    NoteEvent: One note of a score: which voice plays what pitch, when and how loud.

Purpose:
    This module is the shared language between scores and instruments.
    Scores only write notes, and instruments only read them.
    Times are in beats, so a score's tempo can change without rewriting it.

Description:
    NoteEvent is a frozen slotted dataclass, so it is safe to hand to a worker thread.
    Pitch is a MIDI note number, where 62 is the D above middle C and fractions are out of tune.
    Pan runs from -1 on the left to 1 on the right.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NoteEvent:
    voice: str
    start: float
    length: float
    pitch: float
    velocity: float = 0.8
    pan: float = 0.0
