"""
Classes or Structs:
    GoodsHandlingRecipe: Recipe for taking or dropping potions, papers, books, cloth and trinkets.

Purpose:
    This module gives the softer contents of the bag their own voices.
    Potions bubble and clink, scrolls crinkle, books thump shut and jewels tinkle.
    The player can tell by ear what is in their hand without reading its name.

Description:
    GoodsHandlingRecipe is a Strategy built on BaseSoundRecipe with one builder per material.
    Glass is a pair of high, pure partials, which sets it apart from the rougher ring of metal.
    The material names match the end of the cue names used by the RecipeRegistry.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.impact_layers import click, slice_noise, thump
from aog.audio.dsp.mixing import normalize, overlay
from aog.audio.dsp.oscillators import partials
from aog.audio.dsp.texture_layers import bubbles, clinks, rustle
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe

Layers = list[tuple[float, np.ndarray]]
GLASS_RATIOS = (1.0, 2.32, 4.25)


def glass(rng: np.random.Generator, hz: float, tau: float) -> np.ndarray:
    """A small bottle tapped once."""
    freqs = [hz * r * rng.uniform(0.99, 1.01) for r in GLASS_RATIOS]
    return normalize(partials(freqs, [1.0, 0.5, 0.2], [tau, tau * 0.5, tau * 0.3], tau * 5), 1.0)


class GoodsHandlingRecipe(BaseSoundRecipe):
    def __init__(self, material: str, dropped: bool, level: float) -> None:
        super().__init__(level=level, wet=0.14 if dropped else 0.08)
        self._build = getattr(self, f"_{material}")
        self._dropped = dropped

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        return overlay(self._build(rng, self._dropped))

    @staticmethod
    def _potion(rng: np.random.Generator, dropped: bool) -> Layers:
        pitch = rng.uniform(1900, 2300)
        if dropped:
            return [
                (0.0, glass(rng, pitch * 0.85, 0.07) * 0.8),
                (0.0, thump(rng, 220, 120, 0.08, 0.018) * 0.3),
                (0.09, glass(rng, pitch * 0.95, 0.045) * 0.4),
                (0.04, bubbles(rng, 7, 0.28, 260, 620) * 0.5),
            ]
        return [
            (0.0, glass(rng, pitch, 0.06) * 0.6),
            (0.03, bubbles(rng, 5, 0.18, 380, 850) * 0.55),
        ]

    @staticmethod
    def _paper(rng: np.random.Generator, dropped: bool) -> Layers:
        if dropped:
            return [
                (0.0, normalize(rustle(rng, 0.2, 1400), 1.0) * 0.7),
                (0.12, slice_noise(rng, 0.06, 500, 3000, 0.018) * 0.4),
            ]
        return [
            (0.0, normalize(rustle(rng, 0.16, 2200), 1.0) * 0.8),
            (0.1, normalize(rustle(rng, 0.12, 2800), 1.0) * 0.5),
        ]

    @staticmethod
    def _book(rng: np.random.Generator, dropped: bool) -> Layers:
        if dropped:
            return [
                (0.0, thump(rng, 150, 75, 0.2, 0.04)),
                (0.0, slice_noise(rng, 0.08, 300, 2400, 0.022) * 0.7),
                (0.05, normalize(rustle(rng, 0.14, 1800), 1.0) * 0.25),
            ]
        return [
            (0.0, normalize(rustle(rng, 0.18, 1600), 1.0) * 0.5),
            (0.1, thump(rng, 190, 110, 0.12, 0.025) * 0.6),
        ]

    @staticmethod
    def _cloth(rng: np.random.Generator, dropped: bool) -> Layers:
        if dropped:
            return [
                (0.0, normalize(rustle(rng, 0.24, 500), 1.0) * 0.7),
                (0.09, thump(rng, 120, 70, 0.14, 0.03) * 0.5),
            ]
        return [(0.0, normalize(rustle(rng, 0.22, 700), 1.0) * 0.8)]

    @staticmethod
    def _trinket(rng: np.random.Generator, dropped: bool) -> Layers:
        if dropped:
            layers: Layers = [(0.0, click(rng, 4000) * 0.3)]
            at, gap = 0.0, 0.1
            for index in range(5):
                layers.append((at, clinks(rng, 1, 0.001, 3600, 4400) * 0.7**index))
                at, gap = at + gap, gap * 0.66
            return layers
        return [(0.0, clinks(rng, 3, 0.07, 3200, 4600) * 0.7)]
