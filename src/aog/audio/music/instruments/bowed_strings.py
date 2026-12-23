"""
Classes or Structs:
    BowedStrings: A small group of old fiddles, played in short strokes or as a shiver.

Purpose:
    This module brings threat into the music of the deeper floors.
    Short low strokes drive the pulse forward like something following the player.
    With tremolo switched on, high notes tremble and make the air feel wrong.

Description:
    BowedStrings is a BaseInstrument Strategy that reads two detuned sawtooth wavetables.
    Rosin noise and body resonances make it scrape, and an optional tremolo shakes the volume.
    Short notes get a sharp attack, and trembling notes swell in slowly.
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

SAW = build_wavetable([1.0 / n for n in range(1, 30)])
RELEASE = 0.14


class BowedStrings(BaseInstrument):
    def __init__(self, gain: float, reverb_send: float, tremolo_hz: float = 0.0) -> None:
        super().__init__(gain, reverb_send)
        self._tremolo_hz = tremolo_hz

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        seconds = note.length * seconds_per_beat + RELEASE
        n = sample_count(seconds)
        hz = midi_to_hz(note.pitch)
        wander = 1.0 + 0.003 * sine(rng.uniform(4.5, 6.0), seconds, rng.uniform(0, 6))
        tone = play_wavetable(SAW, hz * wander)
        tone += play_wavetable(SAW, np.full(n, hz * rng.uniform(1.003, 1.007)))
        tone = resonate(resonate(tone, 420, 0.5, 1.5), 1300, 0.4, 1.0)
        tone = lowpass(tone, 1500 + 2200 * note.velocity)
        tone += band(white_noise(rng, seconds), 1800, 6000) * 0.12
        if self._tremolo_hz:
            rate = self._tremolo_hz * rng.uniform(0.92, 1.08)
            tone *= 0.55 + 0.45 * sine(rate, seconds, rng.uniform(0, 6))
            envelope = swell(seconds, seconds * 0.55, seconds * 0.35, 1.5)
        else:
            envelope = swell(seconds, 0.02, RELEASE, 1.0)
            envelope *= np.linspace(1.0, 0.55, n)
        return tone * envelope * note.velocity * self.gain
