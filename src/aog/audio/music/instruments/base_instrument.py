"""
Classes or Structs:
    BaseInstrument: Abstract Strategy that renders one note of a score.

Purpose:
    This module defines what every instrument of the score must provide.
    The renderer can mix any instrument without knowing how it makes sound.
    Each instrument also says how much of it is sent to the hall reverb.

Description:
    BaseInstrument is an abstract base class with one render method and a reverb_send setting.
    Render receives the note, the seconds per beat and a seeded Generator for natural variation.
    Implementations return a mono float64 array that may ring past the note's written length.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np

from aog.audio.music.note_event import NoteEvent


class BaseInstrument(ABC):
    def __init__(self, gain: float, reverb_send: float) -> None:
        self.gain = gain
        self.reverb_send = reverb_send

    @abstractmethod
    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        """Return the mono sound of one note, starting at its onset."""
