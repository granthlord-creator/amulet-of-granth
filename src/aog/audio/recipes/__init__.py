"""
Classes or Structs:
    None

Purpose:
    This package describes how each sound effect of the game is synthesized.
    Every recipe is a small Strategy that layers foley pieces into one finished clip.
    The registry decides which recipe and settings belong to each SoundCue.

Description:
    Recipes extend BaseSoundRecipe and only implement compose, which returns a dry signal.
    The base class adds saturation, room or hall reverb, pitch variation and normalization.
    Recipes are pure numpy code, so the RenderSoundBankJob runs them all on a worker thread.
"""

from __future__ import annotations

from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe, Space
from aog.audio.recipes.recipe_registry import RecipeRegistry

__all__ = ["BaseSoundRecipe", "RecipeRegistry", "Space"]
