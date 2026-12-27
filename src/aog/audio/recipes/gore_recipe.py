"""
Classes or Structs:
    GoreRecipe: Recipe for the extra layer that makes a critical hit land like a hammer.

Purpose:
    This module gives critical hits a weight that ordinary blows do not have.
    It is played on top of the normal weapon sound rather than replacing it.
    The deep boom and wet crunch tell the player at once that something big happened.

Description:
    GoreRecipe is a Strategy built on BaseSoundRecipe that stacks a sub-bass drop, gore and bone
    cracks.
    Strong saturation keeps the layer dense, and the room reverb gives it a short tail.
    It is pure numpy code and runs on a worker thread like every other recipe.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.impact_layers import crack, squelch, tear, thump
from aog.audio.dsp.mixing import overlay
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe


class GoreRecipe(BaseSoundRecipe):
    def __init__(self) -> None:
        super().__init__(level=0.85, wet=0.16, drive=3.0)

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        return overlay(
            [
                (0.0, thump(rng, 95, 35, 0.45, 0.1) * 0.8),
                (0.015, squelch(rng, 0.3)),
                (0.0, crack(rng, 20, 0.05, 900, 6000) * 0.8),
                (0.03, tear(rng, 0.12, 5) * 0.6),
            ]
        )
