"""
Classes or Structs:
    ClinkRecipe: Recipe for small metal sounds: stowing loot in a pouch or coins hitting stone.

Purpose:
    This module makes finding and taking treasure sound rewarding.
    Picking an item up rustles a pouch and clinks its contents.
    Loot dropping from a fallen enemy bounces and rattles on the floor.

Description:
    ClinkRecipe is a Strategy built on BaseSoundRecipe with a bounce flag.
    Pickups stack a leather rustle under a few clinks, and bounces space clinks closer each time.
    Variation comes from random clink pitches and timing on each seeded Generator.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.texture_layers import clinks, rustle
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe

BOUNCES = 6
BOUNCE_GAP = 0.13
BOUNCE_DECAY = 0.68


class ClinkRecipe(BaseSoundRecipe):
    def __init__(self, bounce: bool, level: float) -> None:
        super().__init__(level=level, wet=0.15)
        self._bounce = bounce

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        if not self._bounce:
            return overlay(
                [
                    (0.0, rustle(rng, 0.12, 1200) * 0.4),
                    (0.03, clinks(rng, 3, 0.08, 2200, 3600) * 0.8),
                ]
            )
        layers = []
        at, gap = 0.0, BOUNCE_GAP
        for index in range(BOUNCES):
            layers.append((at, clinks(rng, 2, 0.01, 2400, 4200) * BOUNCE_DECAY**index))
            at += gap
            gap *= BOUNCE_DECAY
        return overlay(layers)
