"""
Classes or Structs:
    None

Purpose:
    This package lights the dungeon with torches, spells and the hero's own lamp.
    Light and shadow set the mood of a floor without changing any rule.
    Everything here is cosmetic, so stealth, sight and rewinds never read it.

Description:
    The module re-exports the fixtures, the collector and the renderers of the lighting pass.
    WorldRenderer composes them between drawing the world and drawing the effects.
    All drawing happens on the main thread.
"""

from __future__ import annotations

from aog.rendering.lighting.fixture_placer import FixturePlacer
from aog.rendering.lighting.fixture_renderer import FixtureRenderer
from aog.rendering.lighting.light_collector import LightCollector
from aog.rendering.lighting.light_fixture import FixtureKind, LightFixture
from aog.rendering.lighting.light_map_renderer import LightMapRenderer
from aog.rendering.lighting.light_mood import LightMood
from aog.rendering.lighting.light_source import LightSource
from aog.rendering.lighting.sight_veil import SightVeil

__all__ = [
    "FixtureKind",
    "FixturePlacer",
    "FixtureRenderer",
    "LightCollector",
    "LightFixture",
    "LightMapRenderer",
    "LightMood",
    "LightSource",
    "SightVeil",
]
