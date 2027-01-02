"""
Classes or Structs:
    BowShotRecipe: Recipe for a bow that is drawn or let go.

Purpose:
    Shooting a bow deserves more than the swish of a missed blow.
    The wood creaks while the string is pulled, and the release is a dry pop with a twang.
    Archers out of sight can be told from casters by it.

Description:
    BowShotRecipe is a Strategy built on BaseSoundRecipe with a flag for the release.
    The pop is a click over a short thump, and a plucked string rings behind it.
    All randomness comes from the generator it is given, so renders are repeatable.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.impact_layers import BONE_RATIOS, click, crack, ring, thump
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.plucked_string import pluck
from aog.audio.dsp.texture_layers import rustle
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe


class BowShotRecipe(BaseSoundRecipe):
    def __init__(self, released: bool, level: float) -> None:
        super().__init__(level=level, wet=0.1)
        self._released = released

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        if not self._released:
            return overlay([(0.0, crack(rng, 9, 0.14, 400, 1800) * 0.5)])
        string = pluck(rng, rng.uniform(165, 195), 0.3, 0.5, 0.4)
        return overlay(
            [
                (0.0, click(rng, 1900, 0.01) * 0.8),
                (0.0, thump(rng, 320, 140, 0.09, 0.02) * 0.9),
                (0.0, ring(rng, rng.uniform(700, 820), 0.02, BONE_RATIOS) * 0.5),
                (0.004, string * 0.7),
                (0.02, rustle(rng, 0.12, 2600) * 0.3),
            ]
        )
