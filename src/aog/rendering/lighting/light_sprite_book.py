"""
Classes or Structs:
    LightSpriteBook: Paints and remembers soft round light sprites.

Purpose:
    This module makes light cheap enough to draw many times per frame.
    A gradient is painted once for each reach, colour and strength and then reused.
    Fixed lights also get the shadows of the walls around them.

Description:
    LightSpriteBook is a Flyweight store with a size limit, and the oldest sprites leave first.
    Shadows come from tcod field of view around the light, smoothed into soft edges.
    Sprites are opaque surfaces meant for additive blending on the main thread.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable, Hashable

import numpy as np
import pygame
import tcod

from aog.core.types import Color, Point
from aog.rendering.lighting.constants import CELLS, FLICKER_STEPS

MAX_SPRITES = 900


class LightSpriteBook:
    def __init__(self) -> None:
        self._sprites: OrderedDict[Hashable, pygame.Surface] = OrderedDict()

    def clear(self) -> None:
        self._sprites.clear()

    @staticmethod
    def step(strength: float) -> int:
        """Strength in whole steps, so that a flicker reuses a handful of sprites."""
        return max(0, round(strength * FLICKER_STEPS))

    def round(self, radius: int, color: Color, strength: float) -> pygame.Surface:
        """A light without shadows, centred in a square of twice its radius."""
        step = self.step(strength)

        def paint() -> pygame.Surface:
            return self._surface(self._falloff(radius * 2, radius, radius, radius), color, step)

        return self._remember(("round", radius, color, step), paint)

    def shadowed(
        self, transparent: np.ndarray, tile: Point, reach: int, color: Color, strength: float
    ) -> pygame.Surface:
        """A light for the tiles around one tile, stopped by walls."""
        step = self.step(strength)

        def paint() -> pygame.Surface:
            size, middle = (reach * 2 + 1) * CELLS, (reach + 0.5) * CELLS
            falloff = self._falloff(size, middle, middle, middle)
            return self._surface(falloff * self._open_to(transparent, tile, reach), color, step)

        return self._remember(("shadow", tile, reach, color, step), paint)

    def _remember(
        self, key: Hashable, paint: Callable[[], pygame.Surface]
    ) -> pygame.Surface:
        sprite = self._sprites.get(key)
        if sprite is None:
            sprite = self._sprites[key] = paint()
            if len(self._sprites) > MAX_SPRITES:
                self._sprites.popitem(last=False)
        else:
            self._sprites.move_to_end(key)
        return sprite

    @staticmethod
    def _falloff(size: int, cx: float, cy: float, radius: float) -> np.ndarray:
        x = np.arange(size) + 0.5
        distance = ((x - cx)[:, None] ** 2 + (x - cy)[None, :] ** 2) / radius**2
        return np.clip(1 - distance, 0, 1) ** 1.6

    @staticmethod
    def _open_to(transparent: np.ndarray, tile: Point, reach: int) -> np.ndarray:
        """How freely light travels from the tile to each cell, from zero to one."""
        span = reach * 2 + 1
        area = np.zeros((span, span), dtype=bool)
        x0, y0 = tile[0] - reach, tile[1] - reach
        width, height = transparent.shape
        left, top = max(0, x0), max(0, y0)
        right, bottom = min(width, x0 + span), min(height, y0 + span)
        area[left - x0 : right - x0, top - y0 : bottom - y0] = transparent[left:right, top:bottom]
        seen = tcod.map.compute_fov(
            area,
            (reach, reach),
            radius=0,
            light_walls=True,
            algorithm=tcod.constants.FOV_SYMMETRIC_SHADOWCAST,
        )
        small = pygame.Surface((span, span), 0, 32)
        pygame.surfarray.blit_array(small, np.repeat(seen[:, :, None] * 255, 3, axis=2))
        large = pygame.transform.smoothscale(small, (span * CELLS, span * CELLS))
        return pygame.surfarray.array3d(large)[:, :, 0] / 255

    @staticmethod
    def _surface(shape: np.ndarray, color: Color, step: int) -> pygame.Surface:
        surface = pygame.Surface(shape.shape, 0, 32)
        tint = np.array(color, dtype=np.float64) * step / FLICKER_STEPS
        pixels = np.clip(shape[:, :, None] * tint, 0, 255).astype(np.uint8)
        pygame.surfarray.blit_array(surface, pixels)
        return surface
