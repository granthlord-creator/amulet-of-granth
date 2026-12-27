"""
Classes or Structs:
    WhooshRecipe: Recipe for swings through the air: misses, dodges and the warrior's cleave.

Purpose:
    This module makes a missed blow still feel like a real swing.
    A dodge adds a flick of cloth so the player hears themself twist away.
    The cleave sweeps across the stereo field and ends with a ringing blade.

Description:
    WhooshRecipe is a Strategy built on BaseSoundRecipe with settings for length and band.
    The swirl option pans the swing from left to right with a time-varying equal-power pan.
    Extra layers such as cloth or a steel ring are switched on by flags.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.impact_layers import ring, thump
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.texture_layers import rustle, whoosh
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe


class WhooshRecipe(BaseSoundRecipe):
    def __init__(
        self,
        seconds: float,
        low: float,
        high: float,
        level: float,
        cloth: bool = False,
        swirl: bool = False,
    ) -> None:
        super().__init__(level=level, wet=0.12, drive=1.2 if swirl else 0.0)
        self._seconds = seconds
        self._low = low
        self._high = high
        self._cloth = cloth
        self._swirl = swirl

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        air = whoosh(rng, self._seconds, self._low, self._high)
        layers = [(0.0, air)]
        if self._cloth:
            layers.append((0.02, rustle(rng, 0.15, 1500) * 0.3))
        if not self._swirl:
            return overlay(layers)
        angle = np.linspace(0.1, np.pi / 2 - 0.1, len(air))
        stereo = np.stack([air * np.cos(angle), air * np.sin(angle)], axis=1) * 1.4
        tail = self._seconds * 0.7
        return overlay(
            [
                (0.0, stereo),
                (tail, ring(rng, rng.uniform(1400, 1700), 0.2) * 0.15),
                (tail, thump(rng, 90, 40, 0.3, 0.1) * 0.45),
            ]
        )
