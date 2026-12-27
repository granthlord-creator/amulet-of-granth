"""
Classes or Structs:
    LiquidKind: Which liquid sound to make: a poison bubble, a drop of blood or a drunk potion.
    LiquidRecipe: Recipe for wet sounds made from bubbles, drips and gulps.

Purpose:
    This module gives poison, bleeding and potions a sound of their own.
    Poison bubbles sickly, bleeding drips and splats, and potions pop their cork and are gulped.
    These quiet sounds tell the player what is ticking away at their health.

Description:
    LiquidRecipe is a Strategy built on BaseSoundRecipe that chooses a layer stack per LiquidKind.
    Bubbles are rising sine chirps, drips are falling chirps, and gulps are low bubbles with breath.
    The potion stack opens with a cork pop made of a click and a fast falling tone.
"""

from __future__ import annotations

from enum import Enum

import numpy as np

from aog.audio.dsp.envelopes import exp_decay
from aog.audio.dsp.filters import lowpass
from aog.audio.dsp.impact_layers import click, squelch
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import glide, sine, white_noise
from aog.audio.dsp.texture_layers import bubbles
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe

GULP_TIMES = (0.22, 0.46, 0.7)


class LiquidKind(Enum):
    POISON = "poison"
    BLEED = "bleed"
    POTION = "potion"


class LiquidRecipe(BaseSoundRecipe):
    def __init__(self, kind: LiquidKind, level: float) -> None:
        super().__init__(level=level, wet=0.12)
        self._kind = kind

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        if self._kind is LiquidKind.POISON:
            return overlay(
                [
                    (0.0, bubbles(rng, 6, 0.18, 220, 600)),
                    (0.0, squelch(rng, 0.14, 900) * 0.35),
                ]
            )
        if self._kind is LiquidKind.BLEED:
            drip = sine(glide(rng.uniform(1200, 1600), 520, 0.05), 0.05) * exp_decay(0.05, 0.012)
            return overlay([(0.0, drip), (0.006, squelch(rng, 0.1) * 0.6)])
        pop = sine(glide(950, 280, 0.04), 0.04) * exp_decay(0.04, 0.01)
        layers = [(0.0, click(rng, 1800) * 0.5), (0.0, pop * 0.8)]
        for at in GULP_TIMES:
            breath = lowpass(white_noise(rng, 0.09), 600) * exp_decay(0.09, 0.03)
            gulp = bubbles(rng, 3, 0.04, 110, 240)
            layers += [(at + rng.uniform(0, 0.03), gulp), (at, breath * 0.4)]
        return overlay(layers)
