"""
Classes or Structs:
    FogOfWarRenderer: Builds the dark overlay that hides unexplored and unseen tiles.

Purpose:
    This module shows what you can see, what you remember and what you have never seen.
    Visible tiles are clear, explored tiles are dimmed and the rest is black.
    The overlay is rebuilt only when the turn or the floor changes.

Description:
    FogOfWarRenderer writes one alpha value per tile with numpy and scales it to tile size.
    The result is cached by a key the caller passes, usually the timeline revision and floor.
    It runs on the main thread because it creates pygame surfaces.
"""

from __future__ import annotations

from collections.abc import Hashable

import numpy as np
import pygame

from aog.rendering.constants import BACKGROUND, TILE

REMEMBERED_ALPHA = 165
UNSEEN_ALPHA = 255


class FogOfWarRenderer:
    def __init__(self, remembered_alpha: int = REMEMBERED_ALPHA) -> None:
        self._remembered = remembered_alpha
        self._key: Hashable = None
        self._surface: pygame.Surface | None = None

    def invalidate(self) -> None:
        self._key = None

    def surface(self, key: Hashable, visible: np.ndarray, explored: np.ndarray) -> pygame.Surface:
        if key != self._key or self._surface is None:
            width, height = visible.shape
            fog = pygame.Surface((width, height), pygame.SRCALPHA)
            alpha = np.where(visible, 0, np.where(explored, self._remembered, UNSEEN_ALPHA)).astype(
                np.uint8
            )
            fog.fill((*BACKGROUND, 0))
            pygame.surfarray.pixels_alpha(fog)[:] = alpha
            self._surface = pygame.transform.scale(fog, (width * TILE, height * TILE))
            self._key = key
        return self._surface
