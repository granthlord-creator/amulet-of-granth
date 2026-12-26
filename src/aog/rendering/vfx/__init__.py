"""
Classes or Structs:
    None (package marker that re-exports the renderers of drawn effects).

Purpose:
    This package draws what the EffectStage is playing.
    It turns the sheets on the disk into pictures and puts them over the dungeon.
    The rest of the rendering code only sees the few classes below.

Description:
    FrameBook is the shared store of pictures, and StageRenderer paints tracks, flights and links.
    ZoneArtRenderer, AuraRenderer and FallenRenderer cover what lasts longer than one effect.
    WallClipper keeps them all off walls, and everything is drawn on the main thread.
"""

from __future__ import annotations

from aog.rendering.vfx.aura_renderer import AuraRenderer
from aog.rendering.vfx.fallen_renderer import FallenRenderer
from aog.rendering.vfx.frame_book import FrameBook
from aog.rendering.vfx.stage_renderer import StageRenderer
from aog.rendering.vfx.wall_clipper import WallClipper
from aog.rendering.vfx.zone_art_renderer import ZoneArtRenderer

__all__ = [
    "AuraRenderer",
    "FallenRenderer",
    "FrameBook",
    "StageRenderer",
    "WallClipper",
    "ZoneArtRenderer",
]
