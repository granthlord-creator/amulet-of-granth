"""
Classes or Structs:
    None

Purpose:
    This package paints the placeholder pixel art in code.
    Characters, gear layers, item icons, monsters and tiles are all drawn on small canvases.
    Real art can later replace a painter without touching the renderers.

Description:
    Each painter draws on a sixteen by sixteen canvas that pixel_canvas outlines and scales up.
    Gear is painted as layers over the body, so whatever you wear shows on your character.
    SpriteAtlas caches every finished surface as a Flyweight.
"""

from __future__ import annotations

from aog.rendering.sprites.sprite_atlas import SpriteAtlas

__all__ = ["SpriteAtlas"]
