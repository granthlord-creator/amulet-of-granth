"""
Classes or Structs:
    InterfaceTouch: The kind of interface action, such as moving, pressing or being refused.
    InterfaceRecipe: Recipe for the light clicks of menus and buttons.

Purpose:
    This module gives buttons a small, dry answer that never tires the ear.
    The clicks are wood and brass, like the workings of the clock on the title screen.
    Moving is a faint tick, pressing is a firm click, and a refusal is a dull knock.

Description:
    InterfaceRecipe is a Strategy built on BaseSoundRecipe that picks layers per InterfaceTouch.
    The sounds have almost no reverb, so they feel close and separate from the dungeon.
    Pressing rises in pitch and going back falls, which tells the two apart without looking.
"""

from __future__ import annotations

from enum import Enum

import numpy as np

from aog.audio.dsp.impact_layers import BONE_RATIOS, click, ring, thump
from aog.audio.dsp.mixing import overlay
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe


class InterfaceTouch(Enum):
    MOVE = "move"
    PRESS = "press"
    BACK = "back"
    DENIED = "denied"


class InterfaceRecipe(BaseSoundRecipe):
    def __init__(self, touch: InterfaceTouch, level: float) -> None:
        super().__init__(level=level, wet=0.03, pitch_jitter=0.02)
        self._touch = touch

    def compose(self, rng: np.random.Generator) -> np.ndarray:
        if self._touch is InterfaceTouch.MOVE:
            return overlay([(0.0, ring(rng, 1500, 0.01, BONE_RATIOS)), (0.0, click(rng) * 0.3)])
        if self._touch is InterfaceTouch.DENIED:
            return overlay(
                [
                    (0.0, thump(rng, 150, 95, 0.1, 0.025)),
                    (0.07, thump(rng, 125, 80, 0.12, 0.03) * 0.8),
                ]
            )
        first, second = (900, 1350) if self._touch is InterfaceTouch.PRESS else (1200, 800)
        return overlay(
            [
                (0.0, ring(rng, first, 0.014, BONE_RATIOS) * 0.8),
                (0.0, click(rng, 2500) * 0.35),
                (0.045, ring(rng, second, 0.018, BONE_RATIOS) * 0.7),
            ]
        )
