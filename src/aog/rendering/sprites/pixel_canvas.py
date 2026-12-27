"""
Classes or Structs:
    None

Purpose:
    This module holds the shared helpers for painting chunky pixel art.
    Every sprite starts as a small transparent canvas and ends outlined and scaled up.
    The white silhouette used for hit flashes is made here too.

Description:
    The canvas function creates a sixteen pixel square surface with alpha.
    The finish function adds a one pixel dark outline from the sprite's mask and scales it.
    The shade function brightens or darkens a colour by a factor, clamped to valid values.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import CANVAS, OUTLINE


def canvas() -> pygame.Surface:
    return pygame.Surface((CANVAS, CANVAS), pygame.SRCALPHA)


def finish(surface: pygame.Surface, scale: int = 2) -> pygame.Surface:
    """Add a 1px dark outline and scale (2x is one tile)."""
    silhouette = pygame.mask.from_surface(surface).to_surface(
        setcolor=OUTLINE, unsetcolor=(0, 0, 0, 0)
    )
    out = canvas()
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        out.blit(silhouette, (dx, dy))
    out.blit(surface, (0, 0))
    return out if scale == 1 else pygame.transform.scale(out, (CANVAS * scale, CANVAS * scale))


def white_version(sprite: pygame.Surface) -> pygame.Surface:
    flash = sprite.copy()
    flash.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
    return flash


def shade(color: Color | tuple[int, ...], factor: float) -> Color:
    r, g, b = (max(0, min(255, int(v * factor))) for v in color[:3])
    return r, g, b
