"""
Classes or Structs:
    RecorderVoice: A wooden recorder that plays the melody in the second half of the loop.

Purpose:
    This module gives the music a singing, human melody over the lute.
    The breathy recorder is one of the most recognizable sounds of medieval music.
    It only enters halfway through, so the loop builds and then settles.

Description:
    RecorderVoice is a BaseInstrument Strategy that mixes a few sine harmonics with breath noise.
    A chiff of noise starts each note, and a delayed vibrato blooms on long notes.
    Short attack and release ramps make phrases sound legato rather than clicky.
"""

from __future__ import annotations

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.envelopes import attack_decay, swell
from aog.audio.dsp.filters import band, lowpass
from aog.audio.dsp.oscillators import midi_to_hz, sample_count, sine, white_noise
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.note_event import NoteEvent

RELEASE = 0.12
VIBRATO_DELAY = 0.35


class RecorderVoice(BaseInstrument):
    def __init__(self, gain: float = 0.22, reverb_send: float = 0.55) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        seconds = note.length * seconds_per_beat + RELEASE
        n = sample_count(seconds)
        hz = midi_to_hz(note.pitch)
        t = np.arange(n) / SAMPLE_RATE
        depth = np.clip((t - VIBRATO_DELAY) / 0.4, 0.0, 1.0) * 0.006
        pitch = hz * (1.0 + depth * sine(rng.uniform(4.8, 5.6), seconds))
        tone = sine(pitch, seconds) + 0.22 * sine(pitch * 2, seconds)
        tone += 0.06 * sine(pitch * 3, seconds)
        breath = band(white_noise(rng, seconds), hz, hz * 4) * 0.07
        chiff = band(white_noise(rng, 0.05), 2000, 8000) * attack_decay(0.05, 0.003, 0.012) * 0.25
        tone = lowpass(tone + breath, 5000)
        tone[: len(chiff)] += chiff
        envelope = swell(seconds, 0.06, RELEASE, 1.0)
        return tone * envelope * note.velocity * self.gain
