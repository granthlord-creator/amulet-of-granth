"""
Classes or Structs:
    ContactShadowPainter: Darkens floor edges where they touch walls and pillars.

Purpose:
    This module gives flat tiles a sense of depth.
    Walls seem to stand on the floor once a soft shadow gathers at their foot.
    The shadow is painted into the map picture, so it costs nothing while playing.

Description:
    ContactShadowPainter keeps one small gradient strip for each of the four sides.
    The shadow below a wall is the deepest, because the light comes from above.
    MapSurfaceBuilder calls it once per floor on the main thread.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.rendering.constants import TILE
from aog.world.tile_type import TileType

BELOW_WALL = (12, 120)
BESIDE_WALL = (8, 70)
ABOVE_WALL = (6, 45)
STEP = 2


class ContactShadowPainter:
    def __init__(self) -> None:
        self._sides = (
            ((0, -1), self._strip(BELOW_WALL), (0, 0)),
            ((0, 1), pygame.transform.flip(self._strip(ABOVE_WALL), False, True), (0, 1)),
            ((-1, 0), pygame.transform.rotate(self._strip(BESIDE_WALL), 90), (0, 0)),
            ((1, 0), pygame.transform.rotate(self._strip(BESIDE_WALL), -90), (1, 0)),
        )

    @staticmethod
    def _strip(shape: tuple[int, int]) -> pygame.Surface:
        depth, alpha = shape
        strip = pygame.Surface((TILE, depth), pygame.SRCALPHA)
        for y in range(0, depth, STEP):
            strip.fill((0, 0, 0, round(alpha * (1 - y / depth))), (0, y, TILE, STEP))
        return strip

    def paint(self, surface: pygame.Surface, tiles: np.ndarray) -> None:
        solid = (tiles == TileType.WALL) | (tiles == TileType.OBSTACLE)
        width, height = tiles.shape
        for x, y in np.argwhere(~solid):
            for (dx, dy), strip, (far_x, far_y) in self._sides:
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height and solid[nx, ny]:
                    left = x * TILE + far_x * (TILE - strip.get_width())
                    top = y * TILE + far_y * (TILE - strip.get_height())
                    surface.blit(strip, (int(left), int(top)))
