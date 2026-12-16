"""
Classes or Structs:
    FanfareRecipe: Recipe for triumphant moments: gaining a level or winning the game.

Purpose:
    This module rewards the player with a short medieval flourish.
    A lute arpeggio climbs over a drum hit while a bell and a soft choir pad bloom behind it.
    Victory uses a longer, fuller version of the same flourish.

Description:
    FanfareRecipe is a Strategy built on BaseSoundRecipe that uses the Karplus-Strong pluck.
    The choir pad is a sawtooth chord pushed through two vowel-like resonances.
    It is placed in the hall reverb so the flourish rings like a great chamber.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import swell
from aog.audio.dsp.filters import lowpass, resonate
from aog.audio.dsp.impact_layers import thump
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import build_wavetable, midi_to_hz, play_wavetable, sample_count
from aog.audio.dsp.plucked_string import pluck
from aog.audio.dsp.texture_layers import bell
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe, Space

LEVEL_NOTES = (62, 66, 69, 74)
VICTORY_NOTES = (50, 57, 62, 66, 69, 74, 78, 81, 86)
PAD_CHORD = (50, 57, 62, 66)
SAW = build_wavetable([1.0 / n for n in range(1, 24)])


class FanfareRecipe(BaseSoundRecipe):
    def __init__(self, grand: bool) -> None:
        super().__init__(level=0.8, wet=0.32, space=Space.HALL, pitch_jitter=0.0)
        self._grand = grand

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        notes = VICTORY_NOTES if self._grand else LEVEL_NOTES
        step = 0.11 if self._grand else 0.075
        pad_seconds = 3.2 if self._grand else 1.6
        layers = [(0.0, thump(rng, 110, 55, 0.5, 0.15) * 0.8)]
        for index, pitch in enumerate(notes):
            note = pluck(rng, midi_to_hz(pitch), 2.0, 0.75, 1.8)
            layers.append((index * step, note * 0.55))
        top = len(notes) * step
        layers.append((top, bell(rng, midi_to_hz(notes[-1]), 0.6) * 0.3))
        layers.append((0.05, self._choir(pad_seconds) * 0.35))
        return overlay(layers)

    @staticmethod
    def _choir(seconds: float) -> np.ndarray:
        n = sample_count(seconds)
        voice = np.zeros(n)
        for pitch in PAD_CHORD:
            for detune in (0.996, 1.004):
                voice += play_wavetable(SAW, np.full(n, midi_to_hz(pitch + 12) * detune))
        voice = resonate(resonate(voice, 750, 0.3, 4.0), 1150, 0.25, 3.0)
        return lowpass(voice, 2600) * swell(seconds, seconds * 0.35, seconds * 0.5)
