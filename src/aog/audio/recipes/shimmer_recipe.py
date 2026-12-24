"""
Classes or Structs:
    ShimmerRecipe: Recipe for magical sparkles: enchanting, healing, reading scrolls and blinking.

Purpose:
    This module gives magic a bright, otherworldly sound that stands apart from steel and flesh.
    Each spell-like action gets its own chord and extras such as paper, crackle or a rising rush.
    The contrast with the gritty combat sounds is the game's fantasy flair.

Description:
    ShimmerRecipe is a Strategy built on BaseSoundRecipe around the shimmer texture layer.
    Optional flags add a scroll rustle before the chord, a rising whoosh, an electric crackle or a
    final pop.
    It sits in the hall reverb so magic blooms and hangs in the air.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.impact_layers import click, crack
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.texture_layers import rustle, shimmer, whoosh
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe, Space


class ShimmerRecipe(BaseSoundRecipe):
    def __init__(
        self,
        notes_hz: tuple[float, ...],
        seconds: float,
        stagger: float,
        level: float,
        scroll: bool = False,
        rush: bool = False,
        crackle: bool = False,
        pop: bool = False,
    ) -> None:
        super().__init__(level=level, wet=0.35, space=Space.HALL, pitch_jitter=0.02)
        self._notes = notes_hz
        self._seconds = seconds
        self._stagger = stagger
        self._scroll = scroll
        self._rush = rush
        self._crackle = crackle
        self._pop = pop

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        start = 0.16 if self._scroll else 0.0
        layers = [(start, shimmer(rng, list(self._notes), self._seconds, self._stagger) * 0.5)]
        if self._scroll:
            layers.append((0.0, rustle(rng, 0.3) * 0.9))
        if self._rush:
            layers.append((0.0, whoosh(rng, 0.5, 600, 5000) * 0.5))
        if self._crackle:
            layers.append((0.0, crack(rng, 28, 0.16, 2000, 9000) * 0.9))
        if self._pop:
            end = start + self._stagger * len(self._notes)
            layers.append((end, click(rng, 1200, 0.012) * 0.8))
        return overlay(layers)
