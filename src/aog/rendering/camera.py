"""
Classes or Structs:
    Camera: Smoothly follows the player and converts between screen and tile positions.

Purpose:
    This module keeps the player near the centre of the screen.
    The view glides after the player instead of jumping a whole tile at a time.
    Mouse clicks need the same maths in reverse to find the tile under the cursor.

Description:
    Camera stores the world pixel position that sits at the centre of the screen.
    The follow method eases towards a target each frame, and snap jumps there at once.
    The offset method adds screen shake and returns where the map's top left corner is drawn.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE

FOLLOW_RATE = 8.0


class Camera:
    def __init__(self) -> None:
        self.x = 0.0
        self.y = 0.0

    def snap_to_tile(self, x: float, y: float) -> None:
        self.x, self.y = x * TILE + TILE / 2, y * TILE + TILE / 2

    def follow_tile(self, x: float, y: float, dt: float) -> None:
        tx, ty = x * TILE + TILE / 2, y * TILE + TILE / 2
        k = min(1.0, dt * FOLLOW_RATE)
        self.x += (tx - self.x) * k
        self.y += (ty - self.y) * k

    def offset(self, shake_x: float = 0.0, shake_y: float = 0.0) -> tuple[int, int]:
        return round(SCREEN_WIDTH / 2 - self.x + shake_x), round(
            SCREEN_HEIGHT / 2 - self.y + shake_y
        )

    def screen_to_tile(self, mx: float, my: float) -> Point:
        wx = mx - SCREEN_WIDTH / 2 + self.x
        wy = my - SCREEN_HEIGHT / 2 + self.y
        return int(wx // TILE), int(wy // TILE)

    @staticmethod
    def tile_center(x: float, y: float) -> tuple[float, float]:
        return x * TILE + TILE / 2, y * TILE + TILE / 2
