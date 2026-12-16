"""
Classes or Structs:
    DroneVoice: A hurdy-gurdy style drone that holds one pitch for a long time.

Purpose:
    This module lays the bed of sound the rest of the music floats on.
    Medieval dance and chant music leans on an unchanging drone of the tonic and fifth.
    The slow swell of the drone gives the floor a brooding, ancient feeling.

Description:
    DroneVoice is a BaseInstrument Strategy that plays a bowed sawtooth from a wavetable.
    A slow vibrato, a wandering swell and two wooden body resonances keep it alive.
    Long fade-ins and fade-outs let the renderer cross-fade the drone over the loop point.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import swell
from aog.audio.dsp.filters import lowpass, resonate
from aog.audio.dsp.oscillators import (
    build_wavetable,
    midi_to_hz,
    play_wavetable,
    sample_count,
    sine,
)
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.note_event import NoteEvent

BOWED = build_wavetable([1.0 / n ** 1.1 for n in range(1, 40)])
FADE_SECONDS = 6.0


class DroneVoice(BaseInstrument):
    def __init__(self, gain: float = 0.16, reverb_send: float = 0.5) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        seconds = note.length * seconds_per_beat
        n = sample_count(seconds)
        hz = midi_to_hz(note.pitch)
        vibrato = 1.0 + 0.0025 * sine(rng.uniform(4.2, 5.2), seconds, rng.uniform(0, 6))
        drift = 1.0 + 0.0015 * sine(rng.uniform(0.05, 0.1), seconds, rng.uniform(0, 6))
        tone = play_wavetable(BOWED, hz * vibrato * drift)
        tone += 0.5 * play_wavetable(BOWED, hz * 1.003 * drift * np.ones(n))
        tone = resonate(resonate(tone, 280, 0.5, 1.5), 1100, 0.4, 1.0)
        tone = lowpass(tone, 2200)
        breathing = 0.75 + 0.25 * sine(rng.uniform(0.04, 0.08), seconds, rng.uniform(0, 6))
        envelope = swell(seconds, FADE_SECONDS, FADE_SECONDS, 1.0) * breathing
        return tone * envelope * note.velocity * self.gain
