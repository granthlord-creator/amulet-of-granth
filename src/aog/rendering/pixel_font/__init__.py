"""
Classes or Structs:
    None

Purpose:
    This package holds the hand-drawn pixel font of the game.
    Text shares the same chunky pixels as the sprites, so the whole screen looks like one piece.
    No font file is needed, which keeps the build a single program.

Description:
    The glyphs module stores every letter as small rows of dots.
    PixelFont turns strings into surfaces and offers the same calls as a pygame font.
    Everything here runs on the main thread, like all other drawing.
"""

from __future__ import annotations

from aog.rendering.pixel_font.pixel_font import PixelFont

__all__ = ["PixelFont"]
