"""
Classes or Structs:
    Camera: Smoothly follows the player and converts between screen and tile positions.

Purpose:
    This module keeps the player a little above the centre of the screen.
    The hotbar covers the bottom edge, so enemies below the player need that extra room.
    Mouse clicks need the same maths in reverse to find the tile under the cursor.

Description:
    Camera stores the world pixel position that sits at the focus point of the screen.
    The follow method eases smoothly towards a target each frame, and snap jumps there at once.
    The offset method adds screen shake and returns where the map's top left corner is drawn.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE

FOLLOW_RATE = 8.0
# High enough to clear the hotbar, and low enough to keep all nine tiles of sight above.
HERO_LIFT = 56
FOCUS_X, FOCUS_Y = SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - HERO_LIFT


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
        return round(FOCUS_X - self.x + shake_x), round(FOCUS_Y - self.y + shake_y)

    def screen_to_tile(self, mx: float, my: float) -> Point:
        wx = mx - FOCUS_X + self.x
        wy = my - FOCUS_Y + self.y
        return int(wx // TILE), int(wy // TILE)

    @staticmethod
    def tile_center(x: float, y: float) -> tuple[float, float]:
        return x * TILE + TILE / 2, y * TILE + TILE / 2
