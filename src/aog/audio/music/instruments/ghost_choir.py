"""
Classes or Structs:
    GhostChoir: Distant voices that sing a vowel and slowly sag out of tune.

Purpose:
    This module gives the deeper floors a human sound that is not quite human.
    The voices drift apart and sink at the end of a note, which is what makes them uncanny.
    On the boss floor the same choir becomes a wall of sound.

Description:
    GhostChoir is a BaseInstrument Strategy that sums three detuned voices per note.
    Two formant resonances shape an open vowel, and a slow glide pulls the pitch down.
    It is sent mostly to the hall reverb, so it seems to come from far away.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import swell
from aog.audio.dsp.filters import band, lowpass, resonate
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

VOICE = build_wavetable([1.0 / n**1.2 for n in range(1, 24)])
DETUNE = (0.993, 1.0, 1.008)
SAG = 0.02


class GhostChoir(BaseInstrument):
    def __init__(self, gain: float = 0.045, reverb_send: float = 0.9) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        seconds = note.length * seconds_per_beat
        n = sample_count(seconds)
        sag = 1.0 - SAG * np.linspace(0.0, 1.0, n) ** 3
        tone = np.zeros(n)
        for ratio in DETUNE:
            wobble = 1.0 + 0.005 * sine(rng.uniform(3.5, 5.5), seconds, rng.uniform(0, 6))
            tone += play_wavetable(VOICE, midi_to_hz(note.pitch) * ratio * wobble * sag)
        tone = resonate(resonate(tone, 650, 0.3, 4.0), 1080, 0.25, 3.0)
        tone = lowpass(tone, 2400) + band(white_noise(rng, seconds), 900, 3500) * 0.1
        return tone * swell(seconds, seconds * 0.4, seconds * 0.45) * note.velocity * self.gain
