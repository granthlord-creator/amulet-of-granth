"""
Classes or Structs:
    FrameDrum: A large hand drum, like a bodhran, struck in the centre or at the rim.

Purpose:
    This module gives the music a slow, heavy heartbeat.
    A deep centre stroke lands on strong beats and a light rim tap fills between them.
    It keeps the ambient piece moving without making it busy.

Description:
    FrameDrum is a BaseInstrument Strategy where pitch 0 means a centre stroke and 1 a rim tap.
    The centre stroke is a falling low sine with skin noise, and the rim tap is short and bright.
    Velocity scales both loudness and the length of the boom.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import attack_decay, exp_decay
from aog.audio.dsp.filters import band, lowpass
from aog.audio.dsp.oscillators import glide, sine, white_noise
from aog.audio.music.instruments.base_instrument import BaseInstrument
from aog.audio.music.note_event import NoteEvent

RIM = 1


class FrameDrum(BaseInstrument):
    def __init__(self, gain: float = 0.55, reverb_send: float = 0.4) -> None:
        super().__init__(gain, reverb_send)

    def render(
        self, note: NoteEvent, seconds_per_beat: float, rng: np.random.Generator
    ) -> np.ndarray:
        if note.pitch == RIM:
            seconds = 0.25
            tone = sine(glide(210, 160, seconds), seconds) * exp_decay(seconds, 0.05)
            slap = band(white_noise(rng, seconds), 800, 5000) * exp_decay(seconds, 0.015)
            return (tone * 0.6 + slap * 0.5) * note.velocity * self.gain
        seconds = 1.2
        tau = 0.2 + 0.2 * note.velocity
        boom = sine(glide(rng.uniform(92, 100), 58, seconds, 0.6), seconds)
        boom *= exp_decay(seconds, tau)
        skin = lowpass(white_noise(rng, seconds), 900) * attack_decay(seconds, 0.001, 0.04)
        return (boom + skin * 0.5) * note.velocity * self.gain
