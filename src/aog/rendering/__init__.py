"""
Classes or Structs:
    None

Purpose:
    This package draws the game world with pygame-ce.
    It owns sprites, the camera, the map surface, entities, fog of war and visual effects.
    It only reads game state and never changes it.

Description:
    Sprites are painted in code at startup and cached in the SpriteAtlas Flyweight.
    WorldRenderer composes smaller renderers for the map, items, entities, effects and fog.
    Every call in this package runs on the main thread, as pygame requires.
"""

from __future__ import annotations

from aog.rendering.camera import Camera
from aog.rendering.font_book import FontBook
from aog.rendering.text_renderer import TextRenderer
from aog.rendering.visual_tracker import VisualTracker
from aog.rendering.world_renderer import WorldRenderer

__all__ = ["Camera", "FontBook", "TextRenderer", "VisualTracker", "WorldRenderer"]
