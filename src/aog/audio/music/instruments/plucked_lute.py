"""
Classes or Structs:
    PluckedLute: A gut-strung lute played with the fingers.

Purpose:
    This module is the lead voice of the medieval score.
    It plays slow arpeggios that outline each chord, like a minstrel in an empty hall.
    Its warm, woody pluck is what makes the music sound old.

Description:
    PluckedLute is a BaseInstrument Strategy built on the Karplus-Strong pluck function.
    Velocity sets both loudness and brightness, and low notes ring longer than high ones.
    A gentle body resonance around 250 hertz adds the wooden lute bowl.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.filters import resonate
from aog.audio.dsp.oscillators import midi_to_hz
from aog.audio.dsp.plucked_string import pluck
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.note_event import NoteEvent

MAX_RING = 4.5


class PluckedLute(BaseInstrument):
    def __init__(self, gain: float = 0.5, reverb_send: float = 0.45) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        ring_time = float(np.interp(note.pitch, (40, 80), (4.0, 1.6)))
        seconds = min(MAX_RING, note.length * seconds_per_beat + ring_time * 0.6)
        brightness = 0.25 + 0.5 * note.velocity
        tone = pluck(rng, midi_to_hz(note.pitch), seconds, brightness, ring_time)
        tone = resonate(tone, 250, 0.6, 0.6)
        return tone * note.velocity * self.gain
