"""
Classes or Structs:
    RemainsRecipe: Recipe for a corpse that swells up, and for the burst that follows.

Purpose:
    This module gives volatile remains a warning that sounds like nothing else.
    The swelling creaks and bubbles higher and higher, so the player knows it will not hold.
    The burst is deep and wet, and carries farther than an ordinary death.

Description:
    RemainsRecipe is a Strategy built on BaseSoundRecipe with one layer stack for each stage.
    Stretched skin is a rising sine with a flutter, and the burst stacks a thump on wet gore.
    It is pure numpy code and runs on a worker thread like every other recipe.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import swell
from aog.audio.dsp.impact_layers import squelch, tear, thump
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import glide, sine
from aog.audio.dsp.texture_layers import bubbles
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe

SWELL_SECONDS = 1.0


class RemainsRecipe(BaseSoundRecipe):
    def __init__(self, bursting: bool, level: float) -> None:
        super().__init__(level=level, wet=0.2, drive=2.5 if bursting else 1.0)
        self._bursting = bursting

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        return self._burst(rng) if self._bursting else self._swell(rng)

    @staticmethod
    def _swell(rng: np.random.Generator) -> np.ndarray:
        skin = sine(glide(70 * rng.uniform(0.95, 1.05), 190, SWELL_SECONDS), SWELL_SECONDS)
        skin *= 0.7 + 0.3 * sine(17.0, SWELL_SECONDS)
        return overlay(
            [
                (0.0, skin * swell(SWELL_SECONDS, 0.75, 0.2) * 0.7),
                (0.1, bubbles(rng, 14, 0.8, 180, 620) * 0.6),
                (0.55, squelch(rng, 0.35, 1200.0) * 0.4),
            ]
        )

    @staticmethod
    def _burst(rng: np.random.Generator) -> np.ndarray:
        return overlay(
            [
                (0.0, thump(rng, 120, 38, 0.5, 0.13) * 0.9),
                (0.0, tear(rng, 0.2, 9) * 0.7),
                (0.02, squelch(rng, 0.45, 2400.0)),
                (0.16, squelch(rng, 0.3) * 0.5),
            ]
        )
