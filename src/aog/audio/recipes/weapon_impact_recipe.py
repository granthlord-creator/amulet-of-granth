"""
Classes or Structs:
    ImpactStyle: The kind of blow, such as a blade, a mace, a bite or a strike on bone.
    WeaponImpactRecipe: Recipe for the crunchy, heavy sound of a weapon landing.

Purpose:
    This module makes every landed blow feel like it truly hit something.
    Blades slice and ring, maces crush bone, axes chop, and teeth tear.
    Skeletons, wraiths and thorns get their own materials so enemies sound different.

Description:
    WeaponImpactRecipe is a Strategy built on BaseSoundRecipe and picks a layer stack per style.
    Each stack starts with a sharp click and a low thump, then adds slice, crack, ring and gore.
    Heavy tanh saturation glues the layers together into one punchy transient.
"""

from __future__ import annotations

from enum import Enum

import numpy as np

from aog.audio.dsp.impact_layers import (
    BONE_RATIOS,
    click,
    crack,
    ring,
    slice_noise,
    squelch,
    tear,
    thump,
)
from aog.audio.dsp.mixing import overlay
from aog.audio.dsp.oscillators import partials
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe, Space


class ImpactStyle(Enum):
    BLADE = "blade"
    BLUNT = "blunt"
    AXE = "axe"
    BITE = "bite"
    BONE = "bone"
    SPECTRAL = "spectral"
    THORNS = "thorns"


DRIVE = {
    ImpactStyle.BLADE: 2.2,
    ImpactStyle.BLUNT: 2.8,
    ImpactStyle.AXE: 2.6,
    ImpactStyle.BITE: 2.0,
    ImpactStyle.BONE: 1.8,
    ImpactStyle.SPECTRAL: 1.4,
    ImpactStyle.THORNS: 1.6,
}


class WeaponImpactRecipe(BaseSoundRecipe):
    def __init__(self, style: ImpactStyle, level: float = 0.95) -> None:
        spectral = style is ImpactStyle.SPECTRAL
        super().__init__(
            level=level,
            wet=0.3 if spectral else 0.13,
            space=Space.HALL if spectral else Space.ROOM,
            drive=DRIVE[style],
        )
        self._style = style

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        builder = getattr(self, f"_{self._style.value}")
        return overlay(builder(rng))

    @staticmethod
    def _blade(rng: np.random.Generator) -> list[tuple[float, np.ndarray]]:
        return [
            (0.0, click(rng, 2500) * 0.9),
            (0.0, slice_noise(rng, 0.11, 900, 6000, 0.035)),
            (0.001, ring(rng, rng.uniform(1700, 2400), 0.09) * 0.2),
            (0.003, thump(rng, 170, 65, 0.22, 0.045) * 0.55),
            (0.004, crack(rng, 6, 0.02) * 0.5),
            (0.012, squelch(rng, 0.14) * 0.6),
        ]

    @staticmethod
    def _blunt(rng: np.random.Generator) -> list[tuple[float, np.ndarray]]:
        return [
            (0.0, click(rng, 1500) * 0.8),
            (0.0, thump(rng, 130, 50, 0.35, 0.07) * 0.75),
            (0.0, slice_noise(rng, 0.07, 250, 1800, 0.03)),
            (0.004, crack(rng, 16, 0.03, 900, 5000) * 0.9),
            (0.002, ring(rng, rng.uniform(340, 420), 0.05) * 0.15),
            (0.01, squelch(rng, 0.1, 1200) * 0.5),
        ]

    @staticmethod
    def _axe(rng: np.random.Generator) -> list[tuple[float, np.ndarray]]:
        return [
            (0.0, click(rng, 2000) * 0.9),
            (0.0, slice_noise(rng, 0.09, 600, 4500, 0.03)),
            (0.002, crack(rng, 12, 0.025, 1500, 7000) * 0.8),
            (0.003, thump(rng, 150, 55, 0.3, 0.06) * 0.65),
            (0.001, ring(rng, rng.uniform(1300, 1700), 0.07) * 0.18),
            (0.015, squelch(rng, 0.16) * 0.6),
        ]

    @staticmethod
    def _bite(rng: np.random.Generator) -> list[tuple[float, np.ndarray]]:
        return [
            (0.0, click(rng, 3000) * 0.4),
            (0.0, tear(rng, 0.16, 9) * 0.9),
            (0.002, thump(rng, 200, 80, 0.2, 0.045) * 0.6),
            (0.01, squelch(rng, 0.18, 2200) * 0.6),
            (0.0, crack(rng, 4, 0.05) * 0.2),
        ]

    @staticmethod
    def _bone(rng: np.random.Generator) -> list[tuple[float, np.ndarray]]:
        return [
            (0.0, click(rng, 2500)),
            (0.0, ring(rng, rng.uniform(700, 950), 0.045, BONE_RATIOS) * 0.7),
            (0.002, crack(rng, 12, 0.05, 1500, 7000) * 0.6),
            (0.002, thump(rng, 170, 90, 0.2, 0.04) * 0.5),
            (0.03, crack(rng, 20, 0.18, 1800, 7000) * 0.25),
        ]

    @staticmethod
    def _spectral(rng: np.random.Generator) -> list[tuple[float, np.ndarray]]:
        freqs = [rng.uniform(2800, 6200) for _ in range(6)]
        glass = partials(freqs, [0.5] * 6, [rng.uniform(0.12, 0.3) for _ in freqs], 1.2)
        return [
            (0.0, click(rng, 4000) * 0.5),
            (0.0, thump(rng, 110, 50, 0.3, 0.06) * 0.45),
            (0.0, slice_noise(rng, 0.5, 2000, 9000, 0.12) * 0.5),
            (0.004, glass * 0.35),
        ]

    @staticmethod
    def _thorns(rng: np.random.Generator) -> list[tuple[float, np.ndarray]]:
        return [
            (0.0, crack(rng, 10, 0.04, 2000, 8000)),
            (0.0, slice_noise(rng, 0.06, 3000, 9000, 0.02) * 0.7),
            (0.005, squelch(rng, 0.08) * 0.4),
        ]
