"""
Classes or Structs:
    ArmorHurtRecipe: Recipe for a blow landing on the player's mail or leather.

Purpose:
    This module tells the player by ear what their armour just absorbed.
    Mail and plate rattle and jingle, while leather and cloth slap dully.
    It is layered under the enemy's attack sound when the player is hit.

Description:
    ArmorHurtRecipe is a Strategy built on BaseSoundRecipe with one flag for metal armour.
    Metal uses chain jingle and buckle clinks, and leather uses a slap and cloth rustle.
    Both share a body thump so being hit always feels physical.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.impact_layers import click, slice_noise, thump
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.texture_layers import chain_jingle, clinks, rustle
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe


class ArmorHurtRecipe(BaseSoundRecipe):
    def __init__(self, metal: bool) -> None:
        super().__init__(level=0.75, wet=0.12, drive=1.8)
        self._metal = metal

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        body = (0.0, thump(rng, 140, 65, 0.22, 0.05) * 0.5)
        if self._metal:
            return overlay(
                [
                    (0.0, click(rng, 3000) * 0.6),
                    body,
                    (0.0, chain_jingle(rng, 0.22, 60) * 0.6),
                    (0.004, clinks(rng, 4, 0.05, 1800, 3200) * 0.4),
                ]
            )
        return overlay(
            [
                body,
                (0.0, slice_noise(rng, 0.08, 250, 2200, 0.03) * 0.9),
                (0.01, rustle(rng, 0.12, 900) * 0.3),
            ]
        )
