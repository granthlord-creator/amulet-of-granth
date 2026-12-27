"""
Classes or Structs:
    WindBed: A low, moving wash of air drifting through the dungeon.

Purpose:
    This module makes the music feel like it lives in a cold, deep place.
    It sits far under the instruments, so it is felt more than heard.
    It turns a tune into an ambient soundscape for the floor.

Description:
    WindBed is a BaseInstrument Strategy that mixes two noise bands with slow independent swells.
    A band-sweep makes the wind rise and fall in pitch over the note.
    Long fades let the renderer cross-fade it over the loop point like the drone.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import swell
from aog.audio.dsp.filters import band, lowpass
from aog.audio.dsp.oscillators import sample_count, sine
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.note_event import NoteEvent

FADE_SECONDS = 6.0


class WindBed(BaseInstrument):
    def __init__(self, gain: float = 0.1, reverb_send: float = 0.3) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        seconds = note.length * seconds_per_beat
        n = sample_count(seconds)
        low = lowpass(rng.standard_normal(n), 350)
        mid = band(rng.standard_normal(n), 400, 1300)
        gust_a = 0.5 + 0.5 * sine(rng.uniform(0.03, 0.06), seconds, rng.uniform(0, 6))
        gust_b = 0.5 + 0.5 * sine(rng.uniform(0.07, 0.11), seconds, rng.uniform(0, 6))
        air = low * gust_a + mid * gust_b**2 * 0.5
        air /= np.max(np.abs(air)) or 1.0
        return air * swell(seconds, FADE_SECONDS, FADE_SECONDS, 1.0) * note.velocity * self.gain
