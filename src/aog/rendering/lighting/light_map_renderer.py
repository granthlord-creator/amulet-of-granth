"""
Classes or Structs:
    LightMapRenderer: Adds up all light in a small map and applies it to the picture.

Purpose:
    This module is what turns flat tiles into a lit place.
    The floor's own gloom is the start, and every light source brightens and tints its area.
    The soft edge of sight is applied in the same step, so it costs almost nothing extra.

Description:
    The light map is LIGHT_SCALE times smaller than the screen and locked to the map's pixels.
    Being locked keeps still lights perfectly still while the camera glides.
    The picture is multiplied and then doubled, so NEUTRAL light leaves the colours unchanged.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

import numpy as np
import pygame

from aog.core.types import Color
from aog.effects.color_math import dimmed
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from aog.rendering.lighting.constants import CELLS, LIGHT_SCALE
from aog.rendering.lighting.light_source import LightSource
from aog.rendering.lighting.light_sprite_book import LightSpriteBook
from aog.rendering.lighting.sight_veil import SightVeil

SIZE = (SCREEN_WIDTH // LIGHT_SCALE + 2, SCREEN_HEIGHT // LIGHT_SCALE + 2)
# Light is summed at this share of its strength, so that bright spots do not clip.
HEADROOM = 0.5
FixedLight = tuple[tuple[int, int], int, Color, float]


class LightMapRenderer:
    def __init__(self, sprites: LightSpriteBook) -> None:
        self._sprites = sprites
        self._map = pygame.Surface(SIZE, 0, 32)
        self._large = pygame.Surface((SIZE[0] * LIGHT_SCALE, SIZE[1] * LIGHT_SCALE), 0, 32)

    def apply(
        self,
        screen: pygame.Surface,
        ambient: Color,
        transparent: np.ndarray,
        fixed: Sequence[FixedLight],
        lights: Iterable[LightSource],
        veil: SightVeil,
        offset: tuple[int, int],
    ) -> None:
        ox, oy = offset
        cell_x, cell_y = -ox // LIGHT_SCALE, -oy // LIGHT_SCALE
        add = pygame.BLEND_RGB_ADD
        self._map.fill(dimmed(ambient, HEADROOM))
        for tile, reach, color, strength in fixed:
            sprite = self._sprites.shadowed(
                transparent, tile, reach, dimmed(color, HEADROOM), strength
            )
            spot = ((tile[0] - reach) * CELLS - cell_x, (tile[1] - reach) * CELLS - cell_y)
            self._map.blit(sprite, spot, special_flags=add)
        for light in lights:
            radius = round(light.reach * CELLS)
            sprite = self._sprites.round(radius, dimmed(light.color, HEADROOM), light.strength)
            x, y = round(light.x / LIGHT_SCALE), round(light.y / LIGHT_SCALE)
            spot = (x - radius - cell_x, y - radius - cell_y)
            self._map.blit(sprite, spot, special_flags=add)
        self._finish(veil.levels(cell_x, cell_y, SIZE))
        pygame.transform.smoothscale(self._map, self._large.get_size(), self._large)
        corner = (cell_x * LIGHT_SCALE + ox, cell_y * LIGHT_SCALE + oy)
        screen.blit(self._large, corner, special_flags=pygame.BLEND_RGB_MULT)
        screen.blit(screen, (0, 0), special_flags=add)

    def _finish(self, levels: np.ndarray) -> None:
        """Bring the sums back to full strength; too bright light keeps its hue."""
        light = pygame.surfarray.array3d(self._map).astype(np.float32) / HEADROOM
        peak = np.maximum(light.max(axis=2), 255.0)
        light *= (levels * 255.0 / peak)[:, :, None]
        pygame.surfarray.blit_array(self._map, light.astype(np.uint8))

    @staticmethod
    def in_view(tile: tuple[int, int], reach: int, offset: tuple[int, int]) -> bool:
        x, y = tile[0] * TILE + offset[0], tile[1] * TILE + offset[1]
        span = (reach + 1) * TILE
        return -span < x < SCREEN_WIDTH + span and -span < y < SCREEN_HEIGHT + span
