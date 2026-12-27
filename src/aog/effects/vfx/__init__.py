"""
Classes or Structs:
    None (package marker that re-exports the stage).

Purpose:
    This package plays the drawn effects of spells, abilities and blows.
    It holds only what is playing and when, while the rendering package draws it.
    Everything here is cosmetic, so the rules and saves never read it.

Description:
    The module re-exports the classes that feedback observers and renderers need.
    EffectBook is the Flyweight with the data, and EffectStage is the running show.
    All of it is updated on the main thread.
"""

from __future__ import annotations

from aog.effects.vfx.anchor import Anchor
from aog.effects.vfx.effect_book import EffectBook
from aog.effects.vfx.effect_stage import EffectStage

__all__ = ["Anchor", "EffectBook", "EffectStage"]
