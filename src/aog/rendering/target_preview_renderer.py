"""
Classes or Structs:
    TargetPreviewRenderer: Draws the aim line and blast area while targeting with the mouse.

Purpose:
    This module shows exactly what a spell or shot would cover before it is fired.
    The flight path is dotted and the area of effect is outlined tile by tile.
    Invalid aims turn red and print the reason under the cursor.

Description:
    TargetPreviewRenderer paints a TargetPreview value produced by a targeting provider.
    It needs only the preview, the camera offset and a TextRenderer for the reason.
    It runs on the main thread and never touches the world.
"""

from __future__ import annotations

import pygame

from aog.core.types import Point
from aog.rendering.constants import RED, TILE
from aog.rendering.text_renderer import TextRenderer
from aog.systems.targeting.target_preview import TargetPreview

AREA_ALPHA = 60


class TargetPreviewRenderer:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text
        self._fill = pygame.Surface((TILE, TILE), pygame.SRCALPHA)

    def draw(
        self,
        screen: pygame.Surface,
        preview: TargetPreview,
        tile: Point,
        offset: tuple[int, int],
        label: str,
    ) -> None:
        color = preview.color if preview.valid else RED
        ox, oy = offset
        for x, y in preview.path:
            center = (x * TILE + ox + TILE // 2, y * TILE + oy + TILE // 2)
            pygame.draw.circle(screen, color, center, 3)
        self._fill.fill((*color, AREA_ALPHA))
        for x, y in preview.area:
            screen.blit(self._fill, (x * TILE + ox, y * TILE + oy))
            pygame.draw.rect(screen, color, (x * TILE + ox, y * TILE + oy, TILE, TILE), 1)
        tx, ty = tile
        pygame.draw.rect(screen, color, (tx * TILE + ox, ty * TILE + oy, TILE, TILE), 3)
        about = preview.note if preview.valid else preview.reason
        caption = f"{label}: {about}" if about else label
        self._text.draw(
            screen,
            caption,
            (tx * TILE + ox + TILE // 2, ty * TILE + oy - 18),
            color,
            18,
            center=True,
        )
