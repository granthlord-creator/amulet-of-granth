"""
Classes or Structs:
    None

Purpose:
    This package holds the short-lived visual effects that give the game its punch.
    Particles, floating numbers, shock rings, screen shake and hit-stop all live here.
    None of it affects the simulation, so rewind and replay stay exact.

Description:
    EffectsLayer owns pooled particles, floating texts, rings and blood decals.
    ImpactTracker holds screen-wide feelings such as shake, hit-stop and the hurt vignette.
    Feedback classes subscribe to game events on the EventBus and turn them into effects.
"""

from __future__ import annotations

from aog.effects.banner import Banner
from aog.effects.effects_layer import EffectsLayer
from aog.effects.feedback_context import FeedbackContext
from aog.effects.impact_tracker import ImpactTracker

__all__ = ["Banner", "EffectsLayer", "FeedbackContext", "ImpactTracker"]
