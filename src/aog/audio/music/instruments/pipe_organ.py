"""
Classes or Structs:
    PipeOrgan: An old church organ with slow, breathing pipes.

Purpose:
    This module gives the Crypts the instrument of their endless funeral.
    Its chords hold on while everything else in the music comes and goes.
    A slightly unsteady wind supply makes it sound old and badly kept.

Description:
    PipeOrgan is a BaseInstrument Strategy that adds four ranks of pipes at octaves and a fifth.
    Each rank is a wavetable tone with a slow pitch drift, and breath noise marks the attack.
    It is sent far into the hall reverb, because it plays from the other end of a great room.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import attack_decay, swell
from aog.audio.dsp.filters import band, lowpass
from aog.audio.dsp.oscillators import (
    build_wavetable,
    midi_to_hz,
    play_wavetable,
    sample_count,
    sine,
    white_noise,
)
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.note_event import NoteEvent

PIPE = build_wavetable([1.0, 0.42, 0.3, 0.16, 0.12, 0.07, 0.05, 0.03])
RANKS = ((0.5, 0.55), (1.0, 1.0), (2.0, 0.45), (3.0, 0.16))
DRIFT = 0.0022
SPEAK_SECONDS, RELEASE_SECONDS = 0.18, 0.5


class PipeOrgan(BaseInstrument):
    def __init__(self, gain: float = 0.05, reverb_send: float = 0.75) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        seconds = note.length * seconds_per_beat + RELEASE_SECONDS
        tone = np.zeros(sample_count(seconds))
        for ratio, level in RANKS:
            drift = 1.0 + DRIFT * sine(rng.uniform(0.3, 0.9), seconds, rng.uniform(0, 6))
            tone += play_wavetable(PIPE, midi_to_hz(note.pitch) * ratio * drift) * level
        breath = band(white_noise(rng, seconds), 700, 2600)
        tone = lowpass(tone, 2600) + breath * attack_decay(seconds, 0.03, 0.12) * 0.25
        attack = min(SPEAK_SECONDS, seconds * 0.3)
        return tone * swell(seconds, attack, RELEASE_SECONDS) * note.velocity * self.gain
