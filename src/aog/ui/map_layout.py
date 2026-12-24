"""
Classes or Structs:
    MapLayout: Frozen placement of a whole floor inside a rectangle on the screen.

Purpose:
    This module says where each tile of the floor sits on a map drawn on the screen.
    The minimap and the large map draw with it, and mouse clicks are read back through it.
    Sharing one calculation means a click always lands on the tile the player sees.

Description:
    MapLayout is a frozen slotted dataclass holding the map corner, its size and pixels per tile.
    The fit method picks the largest whole scale that fits a plate and centres the map in it.
    It is pure arithmetic, so it needs no window and no world.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.core.types import Point

PADDING = 8


@dataclass(frozen=True, slots=True)
class MapLayout:
    left: int
    top: int
    width: int
    height: int
    unit: int

    @classmethod
    def fit(cls, plate: pygame.Rect, shape: tuple[int, int]) -> MapLayout:
        """The largest map of the given (width, height) in tiles that the plate can hold."""
        width, height = shape
        room = plate.inflate(-PADDING * 2, -PADDING * 2)
        unit = max(1, min(room.w // width, room.h // height))
        corner = pygame.Rect(0, 0, width * unit, height * unit)
        corner.center = plate.center
        return cls(corner.x, corner.y, width, height, unit)

    def tile_at(self, pos: tuple[int, int]) -> Point | None:
        x, y = (pos[0] - self.left) // self.unit, (pos[1] - self.top) // self.unit
        return (x, y) if 0 <= x < self.width and 0 <= y < self.height else None

    def center(self, tile: Point) -> tuple[int, int]:
        half = self.unit // 2
        return self.left + tile[0] * self.unit + half, self.top + tile[1] * self.unit + half
