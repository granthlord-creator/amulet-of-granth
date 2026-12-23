"""
Classes or Structs:
    BowedGlass: Metal and glass stroked with a bow, bending as it rings.

Purpose:
    This module adds the strange, watery cries heard in the deeper floors.
    The sound belongs to no scale, so the ear cannot settle on it.
    It is used sparingly, a few times per loop, to keep the player on edge.

Description:
    BowedGlass is a BaseInstrument Strategy that sums inharmonic sines which bend together.
    Each partial swells at its own moment, so the timbre shifts from start to end.
    It leans on the hall reverb and picks a random bend up or down from its seeded Generator.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import swell
from aog.audio.dsp.oscillators import glide, midi_to_hz, sine
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.note_event import NoteEvent

RATIOS = (1.0, 1.47, 2.09, 2.76, 3.41)


class BowedGlass(BaseInstrument):
    def __init__(self, gain: float = 0.16, reverb_send: float = 1.0) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        seconds = note.length * seconds_per_beat
        hz = midi_to_hz(note.pitch)
        bend = glide(1.0, rng.choice((0.9, 0.94, 1.07)), seconds, 2.0)
        tone = np.zeros(len(bend))
        for index, ratio in enumerate(RATIOS):
            attack = rng.uniform(0.25, 0.7)
            shape = swell(seconds, seconds * attack, seconds * (1.0 - attack), 1.6)
            shake = 1.0 + 0.004 * sine(rng.uniform(5.0, 8.0), seconds, rng.uniform(0, 6))
            tone += sine(hz * ratio * bend * shake, seconds) * shape / (index + 1) ** 0.7
        return tone * note.velocity * self.gain
