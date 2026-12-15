"""
Classes or Structs:
    None

Purpose:
    This module names the tiny tuple types used all over the game.
    It makes signatures easier to read than bare tuple annotations.
    It keeps the meaning of a grid point and of a colour consistent between packages.

Description:
    Point is an x and y pair of grid coordinates and Color is an RGB triple.
    Both are plain type aliases, so they cost nothing at runtime.
    Any module may import them because this file has no dependencies.
"""

from __future__ import annotations

Point = tuple[int, int]
Color = tuple[int, int, int]
