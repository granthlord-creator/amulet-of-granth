"""
Classes or Structs:
    FallStyle: How a creature dies: a body hitting stone, bones scattering or a spirit fading.
    BodyFallRecipe: Recipe for the sound of an enemy dying.

Purpose:
    This module makes every kill land with a satisfying, final sound.
    Flesh creatures drop heavily with a bounce and a rattle of gear.
    Skeletons fall apart into clattering bones, and wraiths wail as they fade.

Description:
    BodyFallRecipe is a Strategy built on BaseSoundRecipe that picks a layer stack per FallStyle.
    The body stack uses two thumps for the drop and bounce, and the bone stack scatters rings.
    The spectral stack sends a falling wail into the hall reverb.
"""

from __future__ import annotations

from enum import Enum

import numpy as np

from aog.audio.dsp.envelopes import attack_decay
from aog.audio.dsp.filters import lowpass, sweep
from aog.audio.dsp.impact_layers import BONE_RATIOS, crack, ring, squelch, thump
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import glide, sine, white_noise
from aog.audio.dsp.texture_layers import clinks
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe, Space


class FallStyle(Enum):
    BODY = "body"
    BONES = "bones"
    SPECTRAL = "spectral"


class BodyFallRecipe(BaseSoundRecipe):
    def __init__(self, style: FallStyle) -> None:
        spectral = style is FallStyle.SPECTRAL
        super().__init__(
            level=0.85,
            wet=0.35 if spectral else 0.16,
            space=Space.HALL if spectral else Space.ROOM,
            drive=0.0 if spectral else 2.0,
        )
        self._style = style

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        if self._style is FallStyle.BONES:
            return self._bones(rng)
        if self._style is FallStyle.SPECTRAL:
            return self._spectral(rng)
        scrape = lowpass(white_noise(rng, 0.35), 500) * attack_decay(0.35, 0.03, 0.1)
        return overlay(
            [
                (0.0, thump(rng, 110, 45, 0.4, 0.09) * 0.7),
                (0.0, scrape / (abs(scrape).max() or 1.0) * 0.6),
                (0.0, squelch(rng, 0.25, 1400) * 0.7),
                (0.05, clinks(rng, 3, 0.2, 1500, 3000) * 0.3),
                (rng.uniform(0.1, 0.14), thump(rng, 90, 45, 0.25, 0.06) * 0.4),
            ]
        )

    @staticmethod
    def _bones(rng: np.random.Generator) -> np.ndarray:
        layers = [(0.0, crack(rng, 40, 0.5, 1200, 7000) * 0.6)]
        for index in range(7):
            at = 0.5 * (index / 7) ** 1.3 + rng.uniform(0, 0.03)
            clack = ring(rng, rng.uniform(650, 1100), 0.035, BONE_RATIOS)
            layers.append((at, clack * (1.0 - index / 9)))
        layers.append((0.32, thump(rng, 90, 40, 0.3, 0.08) * 0.5))
        return overlay(layers)

    @staticmethod
    def _spectral(rng: np.random.Generator) -> np.ndarray:
        seconds = 1.2
        pitch = glide(rng.uniform(820, 980), 280, seconds) * (1 + 0.02 * sine(6.0, seconds))
        wail = (sine(pitch, seconds) + 0.3 * sine(pitch * 2.0, seconds)) * attack_decay(
            seconds, 0.05, 0.35
        )
        wind = sweep(white_noise(rng, seconds), 4000, 500, 1.0) * attack_decay(seconds, 0.1, 0.4)
        return overlay([(0.0, wail * 0.5), (0.0, wind), (0.0, thump(rng, 80, 40, 0.3, 0.1) * 0.4)])
