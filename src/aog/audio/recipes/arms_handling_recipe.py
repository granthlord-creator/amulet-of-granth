"""
Classes or Structs:
    ArmsHandlingRecipe: Recipe for taking or dropping weapons, ammunition and metal armour.

Purpose:
    This module gives each kind of weapon its own voice in the player's hands.
    A sword zings, a mace thuds, an axe bites and rings, and a bow creaks and twangs.
    Taking an item is short and light, while dropping it lands on stone with weight.

Description:
    ArmsHandlingRecipe is a Strategy built on BaseSoundRecipe with one builder per material.
    Builders stack impact and texture layers, and a flag switches between taking and dropping.
    The material names match the end of the cue names used by the RecipeRegistry.
"""

from __future__ import annotations

import numpy as np

from aog.audio.dsp.envelopes import swell
from aog.audio.dsp.filters import sweep
from aog.audio.dsp.impact_layers import BONE_RATIOS, click, crack, ring, thump
from aog.audio.dsp.mixing import normalize, overlay
from aog.audio.dsp.oscillators import white_noise
from aog.audio.dsp.plucked_string import pluck
from aog.audio.dsp.texture_layers import chain_jingle, clinks, rustle
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe

Layers = list[tuple[float, np.ndarray]]


class ArmsHandlingRecipe(BaseSoundRecipe):
    def __init__(self, material: str, dropped: bool, level: float) -> None:
        super().__init__(level=level, wet=0.16 if dropped else 0.1)
        self._build = getattr(self, f"_{material}")
        self._dropped = dropped

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        return overlay(self._build(rng, self._dropped))

    @staticmethod
    def _blade(rng: np.random.Generator, dropped: bool) -> Layers:
        pitch = rng.uniform(2500, 3000)
        if dropped:
            return [
                (0.0, click(rng, 3000) * 0.7),
                (0.0, ring(rng, pitch * 0.8, 0.16) * 0.7),
                (0.0, thump(rng, 160, 80, 0.12, 0.025) * 0.3),
                (0.13, ring(rng, pitch * 0.9, 0.1) * 0.4),
                (0.21, ring(rng, pitch, 0.07) * 0.2),
            ]
        zing = normalize(sweep(white_noise(rng, 0.2), 3000, 8500, 0.3), 1.0)
        return [
            (0.0, zing * swell(0.2, 0.14, 0.04, 1.4) * 0.5),
            (0.1, ring(rng, pitch, 0.24) * 0.6),
        ]

    @staticmethod
    def _blunt(rng: np.random.Generator, dropped: bool) -> Layers:
        if dropped:
            return [
                (0.0, thump(rng, 120, 45, 0.35, 0.075)),
                (0.0, click(rng, 900, 0.012) * 0.35),
                (0.002, crack(rng, 6, 0.03, 500, 2500) * 0.3),
                (0.17, thump(rng, 105, 50, 0.2, 0.04) * 0.4),
            ]
        return [
            (0.0, rustle(rng, 0.09, 900) * 0.25),
            (0.03, thump(rng, 150, 70, 0.22, 0.045)),
            (0.03, ring(rng, rng.uniform(300, 380), 0.035, BONE_RATIOS) * 0.25),
        ]

    @staticmethod
    def _axe(rng: np.random.Generator, dropped: bool) -> Layers:
        pitch = rng.uniform(1300, 1600)
        if dropped:
            return [
                (0.0, thump(rng, 140, 60, 0.28, 0.055) * 0.8),
                (0.0, crack(rng, 8, 0.025, 900, 5000) * 0.6),
                (0.0, ring(rng, pitch, 0.1) * 0.4),
                (0.15, ring(rng, 520, 0.03, BONE_RATIOS) * 0.4),
            ]
        return [
            (0.0, ring(rng, 480, 0.03, BONE_RATIOS) * 0.5),
            (0.0, thump(rng, 170, 90, 0.15, 0.03) * 0.5),
            (0.04, ring(rng, pitch, 0.15) * 0.5),
        ]

    @staticmethod
    def _bow(rng: np.random.Generator, dropped: bool) -> Layers:
        knock = ring(rng, rng.uniform(420, 520), 0.035, BONE_RATIOS)
        string = pluck(rng, rng.uniform(125, 150), 0.4, 0.55, 0.45)
        if dropped:
            return [
                (0.0, knock * 0.9),
                (0.0, thump(rng, 180, 90, 0.14, 0.03) * 0.5),
                (0.02, string * 0.35),
                (0.12, ring(rng, 600, 0.025, BONE_RATIOS) * 0.45),
            ]
        return [(0.0, crack(rng, 7, 0.09, 500, 2200) * 0.3), (0.06, string * 0.8)]

    @staticmethod
    def _ammo(rng: np.random.Generator, dropped: bool) -> Layers:
        count, spread = (9, 0.28) if dropped else (5, 0.1)
        layers: Layers = [(0.0, rustle(rng, 0.12, 1500) * 0.3)]
        for _ in range(count):
            shaft = ring(rng, rng.uniform(900, 1700), 0.018, BONE_RATIOS)
            layers.append((rng.uniform(0.0, spread), shaft * rng.uniform(0.3, 0.8)))
        layers.append((0.02, clinks(rng, 3, spread, 3000, 4800) * 0.25))
        return layers

    @staticmethod
    def _metal(rng: np.random.Generator, dropped: bool) -> Layers:
        if dropped:
            return [
                (0.0, thump(rng, 130, 60, 0.25, 0.05) * 0.7),
                (0.0, ring(rng, rng.uniform(620, 780), 0.12) * 0.55),
                (0.0, chain_jingle(rng, 0.35, 70) * 0.45),
                (0.14, clinks(rng, 4, 0.12, 1100, 2200) * 0.35),
            ]
        return [
            (0.0, chain_jingle(rng, 0.2, 40) * 0.6),
            (0.01, clinks(rng, 3, 0.09, 1400, 2600) * 0.5),
            (0.0, rustle(rng, 0.12, 700) * 0.3),
        ]
