"""
Classes or Structs:
    SpriteLook: One finished picture of a figure and its place on the tile.

Purpose:
    Still pictures and moving ones have different sizes.
    The renderers only need to know where a picture goes, seen from the corner of its tile.
    This small value tells them, so they never have to care which kind it is.

Description:
    SpriteLook is a frozen dataclass with the picture and its white copy for hit flashes.
    Left and top are screen pixels from the corner of the tile.
    The still factory puts a picture with its feet in the middle of the tile's lower edge.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.rendering.constants import TILE


@dataclass(frozen=True, slots=True, eq=False)
class SpriteLook:
    image: pygame.Surface
    white: pygame.Surface
    left: int
    top: int

    @classmethod
    def still(cls, sprites: tuple[pygame.Surface, pygame.Surface]) -> SpriteLook:
        """Tall pictures stand on their tile and reach above it."""
        image, white = sprites
        width, height = image.get_size()
        return cls(image, white, -((width - TILE) // 2), TILE - height)
