"""
Classes or Structs:
    BellRecipe: Recipe for bronze bell sounds: a death knell, a time rewind or a bright chime.

Purpose:
    This module adds the fantasy flavour of bells to big and magical moments.
    A low tolling bell marks the hero's death, and a high chime marks a discovery.
    Played backwards, a bell becomes the sound of time running in reverse.

Description:
    BellRecipe is a Strategy built on BaseSoundRecipe around the bell texture layer.
    The reverse flag flips the tone so it swells into a cut-off, and the thud flag adds a body fall.
    It is placed in the hall reverb so it rings through the dungeon.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import fade_edges
from aog.audio.dsp.impact_layers import thump
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.texture_layers import bell
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe, Space


class BellRecipe(BaseSoundRecipe):
    def __init__(
        self,
        hz: float,
        tau: float,
        level: float,
        reverse: bool = False,
        thud: bool = False,
        wet: float = 0.3,
    ) -> None:
        super().__init__(level=level, wet=wet, space=Space.HALL, pitch_jitter=0.015)
        self._hz = hz
        self._tau = tau
        self._reverse = reverse
        self._thud = thud

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        tone = bell(rng, self._hz, self._tau)
        if self._reverse:
            tone = fade_edges(tone[::-1].copy(), 0.01, 0.004)
        if not self._thud:
            return tone
        return overlay([(0.0, tone), (0.0, thump(rng, 70, 30, 0.8, 0.25) * 1.2)])
