"""
Classes or Structs:
    SightVeil: Soft version of the fog of war that becomes part of the light map.

Purpose:
    This module lets the edge of sight melt into darkness instead of ending in hard squares.
    Newly seen tiles fade in, and places you left behind sink back into memory.
    Tiles that were never seen stay completely black, so nothing is given away.

Description:
    SightVeil keeps one seen and one known level per tile and eases them towards the world's masks.
    The levels on screen are scaled up smoothly and turned into one brightness per light map cell.
    A new map object snaps the levels, because there is nothing to fade from.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.rendering.lighting.constants import CELLS, REMEMBERED_LEVEL, SIGHT_FADE_RATE

EDGE_START = 0.5
EDGE_SLOPE = 3.2


class SightVeil:
    def __init__(self) -> None:
        self._map_id: int | None = None
        self._seen = np.zeros((0, 0), dtype=np.float32)
        self._known = np.zeros((0, 0), dtype=np.float32)

    def update(self, map_id: int, visible: np.ndarray, explored: np.ndarray, dt: float) -> None:
        if map_id != self._map_id:
            self._map_id = map_id
            self._seen = visible.astype(np.float32)
            self._known = explored.astype(np.float32)
            return
        k = min(1.0, dt * SIGHT_FADE_RATE)
        self._seen += (visible - self._seen) * k
        self._known += (explored - self._known) * k
        self._known[~explored] = 0.0

    def levels(self, cell_x: int, cell_y: int, size: tuple[int, int]) -> np.ndarray:
        """Brightness from zero to one of the light map cells from cell_x, cell_y on."""
        x0, y0 = cell_x // CELLS - 1, cell_y // CELLS - 1
        across, down = size[0] // CELLS + 4, size[1] // CELLS + 4
        levels = np.zeros((across, down, 3), dtype=np.uint8)
        width, height = self._seen.shape
        left, top = max(0, x0), max(0, y0)
        right, bottom = min(width, x0 + across), min(height, y0 + down)
        if left < right and top < bottom:
            target = levels[left - x0 : right - x0, top - y0 : bottom - y0]
            target[:, :, 0] = self._known[left:right, top:bottom] * 255
            target[:, :, 1] = self._seen[left:right, top:bottom] * 255
        small = pygame.Surface((across, down), 0, 32)
        pygame.surfarray.blit_array(small, levels)
        large = pygame.transform.smoothscale(small, (across * CELLS, down * CELLS))
        sx, sy = cell_x - x0 * CELLS, cell_y - y0 * CELLS
        soft = pygame.surfarray.array3d(large)[sx : sx + size[0], sy : sy + size[1]]
        soft = soft.astype(np.float32) / 255
        known = np.clip((soft[:, :, 0] - EDGE_START) * EDGE_SLOPE, 0, 1)
        return known * (REMEMBERED_LEVEL + (1 - REMEMBERED_LEVEL) * soft[:, :, 1])
