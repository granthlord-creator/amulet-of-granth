"""
Classes or Structs:
    Scene: Everything the world renderer needs to draw one frame.

Purpose:
    This module bundles the world with its presentation state for drawing.
    Light, particles and sight all depend on several of these parts at once.
    One value keeps the drawing methods short and alike.

Description:
    Scene is a frozen slotted dataclass that PlayingView builds from the GameSession each frame.
    It only holds references, so building it costs almost nothing.
    Renderers read it on the main thread and never change what it points to.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from aog.ecs.world import World
from aog.effects.effects_layer import EffectsLayer
from aog.rendering.lighting.light_fixture import LightFixture
from aog.rendering.lighting.light_mood import LightMood
from aog.rendering.projectile_tracker import ProjectileTracker
from aog.rendering.visual_tracker import VisualTracker
from aog.settings.lighting_mode import LightingMode

if TYPE_CHECKING:
    from aog.effects.vfx.effect_stage import EffectStage


@dataclass(frozen=True, slots=True)
class Scene:
    world: World
    explored: np.ndarray
    revision: int
    visuals: VisualTracker
    shots: ProjectileTracker
    effects: EffectsLayer
    stage: EffectStage
    fixtures: tuple[LightFixture, ...]
    mood: LightMood
    lighting: LightingMode
