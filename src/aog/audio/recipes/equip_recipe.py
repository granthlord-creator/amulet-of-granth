"""
Classes or Structs:
    EquipRecipe: Recipe for gearing up: drawing a blade or buckling on armour.

Purpose:
    This module makes changing equipment feel tactile.
    A weapon scrapes out of its scabbard and rings.
    Armour creaks with leather and clinks with buckles and mail.

Description:
    EquipRecipe is a Strategy built on BaseSoundRecipe with a flag for weapons.
    The weapon stack is a rising band-swept scrape ending in a steel ring.
    The armour stack mixes a leather rustle with buckle clinks and a little chain jingle.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import swell
from aog.audio.dsp.filters import sweep
from aog.audio.dsp.impact_layers import ring
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import white_noise
from aog.audio.dsp.texture_layers import chain_jingle, clinks, rustle
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe

DRAW_SECONDS = 0.38


class EquipRecipe(BaseSoundRecipe):
    def __init__(self, weapon: bool) -> None:
        super().__init__(level=0.6, wet=0.14)
        self._weapon = weapon

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        if self._weapon:
            scrape = sweep(white_noise(rng, DRAW_SECONDS), 2600, 6500, 0.35)
            scrape *= swell(DRAW_SECONDS, 0.12, 0.08, 1.0)
            return overlay(
                [
                    (0.0, scrape),
                    (DRAW_SECONDS - 0.02, ring(rng, rng.uniform(2300, 2800), 0.25) * 0.35),
                ]
            )
        return overlay(
            [
                (0.0, rustle(rng, 0.25, 600) * 0.6),
                (0.02, clinks(rng, 4, 0.25, 1200, 2600) * 0.4),
                (0.05, chain_jingle(rng, 0.25, 30) * 0.3),
            ]
        )
