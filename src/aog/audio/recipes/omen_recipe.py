"""
Classes or Structs:
    OmenKind: Which ominous sound to make: a foe noticing you, a curse, a shriek or creeping fog.
    OmenRecipe: Recipe for tense, threatening sounds.

Purpose:
    This module warns the player by ear when something turns against them.
    A low bowed string swells when an enemy spots you, and a dissonant pulse marks a curse.
    Shrieks scream through the halls and fog hisses as it spreads.

Description:
    OmenRecipe is a Strategy built on BaseSoundRecipe that picks a layer stack per OmenKind.
    Bowed strings use a sawtooth wavetable with rosin noise, and the shriek is a formant-filtered
    glide.
    These sounds use the hall reverb so they feel like they come from the dark.
"""

from __future__ import annotations

from enum import Enum

import numpy as np

from aog.audio.constants import SAMPLE_RATE
from aog.audio.dsp.envelopes import attack_decay, swell
from aog.audio.dsp.filters import band, lowpass, resonate, sweep
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import build_wavetable, glide, play_wavetable, sine, white_noise
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe, Space

SAW = build_wavetable([1.0 / n for n in range(1, 30)])


class OmenKind(Enum):
    NOTICE = "notice"
    CURSE = "curse"
    SHRIEK = "shriek"
    FOG = "fog"


class OmenRecipe(BaseSoundRecipe):
    def __init__(self, kind: OmenKind, level: float) -> None:
        super().__init__(level=level, wet=0.3, space=Space.HALL, pitch_jitter=0.03)
        self._kind = kind

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        return getattr(self, f"_{self._kind.value}")(rng)

    @staticmethod
    def _notice(rng: np.random.Generator) -> np.ndarray:
        seconds = 0.75
        n = len(white_noise(rng, seconds))
        string = np.zeros(n)
        for hz in (73.4, 77.8):
            vibrato = 1 + 0.004 * sine(5.5, seconds)
            string += play_wavetable(SAW, hz * vibrato * np.ones(n))
        string = lowpass(resonate(string, 400, 0.5, 2.0), 1600)
        rosin = band(white_noise(rng, seconds), 1500, 5000) * 0.08
        return (string + rosin) * swell(seconds, 0.45, 0.25, 1.6)

    @staticmethod
    def _curse(rng: np.random.Generator) -> np.ndarray:
        seconds = 0.6
        tremolo = 0.6 + 0.4 * sine(11.0, seconds)
        tones = sine(220.0, seconds) + sine(311.1, seconds) * 0.8 + sine(233.1, seconds) * 0.5
        hiss = band(white_noise(rng, seconds), 2000, 7000) * 0.15
        return (tones * tremolo * 0.4 + hiss) * attack_decay(seconds, 0.03, 0.2)

    @staticmethod
    def _shriek(rng: np.random.Generator) -> np.ndarray:
        rise = glide(rng.uniform(1000, 1300), 2600, 0.27)
        fall = glide(2600, rng.uniform(1300, 1600), 0.63)
        pitch = np.concatenate([rise, fall])
        seconds = len(pitch) / SAMPLE_RATE
        pitch = pitch * (1 + 0.03 * sine(23.0, seconds))
        voice = play_wavetable(SAW, pitch)
        voice = resonate(resonate(voice, 2900, 0.3, 5.0), 1200, 0.4, 2.0)
        rasp = band(white_noise(rng, seconds), 2500, 8000) * 0.3
        return lowpass(voice * 0.4 + rasp, 7000) * swell(seconds, 0.05, 0.4)

    @staticmethod
    def _fog(rng: np.random.Generator) -> np.ndarray:
        seconds = 1.4
        hiss = sweep(white_noise(rng, seconds), 400, 2500, 1.2)
        low = lowpass(white_noise(rng, seconds), 300) * 0.6
        return overlay([(0.0, (hiss + low) * swell(seconds, 0.5, 0.7))])
