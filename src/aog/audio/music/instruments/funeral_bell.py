"""
Classes or Structs:
    FuneralBell: One great bell that tolls slowly in the distance.

Purpose:
    This module gives the Crypts the bell of a funeral that never ended.
    It tolls so rarely that the player waits for the next stroke.
    Its long ring fills the silence between the organ's chords.

Description:
    FuneralBell is a BaseInstrument Strategy that adds the uneven partials of a church bell.
    Low partials ring for many seconds and high ones fade at once, as in real bronze.
    The note's length is ignored, because a struck bell cannot be stopped.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import attack_decay, exp_decay
from aog.audio.dsp.filters import band
from aog.audio.dsp.oscillators import midi_to_hz, sample_count, sine, white_noise
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.note_event import NoteEvent

# Ratio to the struck note, loudness and seconds of ring for each partial.
PARTIALS = (
    (0.5, 0.7, 3.4),
    (1.0, 0.9, 2.4),
    (1.19, 0.6, 1.9),
    (1.5, 0.35, 1.4),
    (2.0, 0.5, 1.1),
    (2.66, 0.2, 0.6),
    (4.1, 0.1, 0.3),
)
RING_SECONDS = 8.0


class FuneralBell(BaseInstrument):
    def __init__(self, gain: float = 0.16, reverb_send: float = 0.7) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        hz = midi_to_hz(note.pitch)
        tone = np.zeros(sample_count(RING_SECONDS))
        for ratio, level, tau in PARTIALS:
            wave = sine(hz * ratio * rng.uniform(0.999, 1.001), RING_SECONDS, rng.uniform(0, 6))
            tone += wave * exp_decay(RING_SECONDS, tau) * level
        strike = band(white_noise(rng, RING_SECONDS), 400, 2600)
        tone += strike * attack_decay(RING_SECONDS, 0.001, 0.03) * 0.5
        return tone * note.velocity * self.gain
