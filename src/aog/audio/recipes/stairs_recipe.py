"""
Classes or Structs:
    StairsRecipe: Recipe for footsteps going down a stone stairwell.

Purpose:
    This module marks the move to another floor with a sense of descent.
    A few heavy steps on gritty stone echo as the stairwell opens up.
    It bridges the cut between two floors so the change does not feel abrupt.

Description:
    StairsRecipe is a Strategy built on BaseSoundRecipe that places evenly spaced step layers.
    Each step is a short thump, gritty noise and a few small cracks of grit, quieter as it descends.
    The hall reverb makes the steps sound like they echo down into the deep.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import attack_decay
from aog.audio.dsp.filters import band
from aog.audio.dsp.impact_layers import crack, thump
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import white_noise
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe, Space

STEPS = 4
STEP_GAP = 0.3


class StairsRecipe(BaseSoundRecipe):
    def __init__(self) -> None:
        super().__init__(level=0.65, wet=0.3, space=Space.HALL, drive=1.5)

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        layers = []
        for index in range(STEPS):
            fade = 1.0 - index * 0.17
            grit = band(white_noise(rng, 0.08), 300, 2500) * attack_decay(0.08, 0.002, 0.02)
            at = index * STEP_GAP + rng.uniform(-0.02, 0.02)
            layers += [
                (max(0.0, at), thump(rng, 140, 70, 0.15, 0.03) * 0.4 * fade),
                (max(0.0, at), grit / (abs(grit).max() or 1.0) * 0.8 * fade),
                (max(0.0, at), crack(rng, 3, 0.02) * 0.4 * fade),
            ]
        return overlay(layers)
