"""
Classes or Structs:
    IconPainter: Paints the small interface icons in any colour.

Purpose:
    This module turns icon shapes into pictures for panels and tooltips.
    The same shape can mean bleeding in red and poison in green.
    Painting them in code keeps them on the same pixel grid as the text.

Description:
    IconPainter reads ICON_SHAPES and mixes a lighter and a darker shade of the given colour.
    A dark outline is added with the shared sprite helpers' approach of a shifted mask.
    Finished icons are cached by name, colour and scale (Flyweight pattern).
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.sprites.pixel_canvas import shade
from aog.ui.theme.constants import OUTLINE, UNIT
from aog.ui.theme.icon_shapes import ICON_SHAPES

ICON_DOTS = 9
ICON_PIXELS = (ICON_DOTS + 2) * UNIT


class IconPainter:
    def __init__(self) -> None:
        self._cache: dict[tuple[str, Color, int], pygame.Surface] = {}

    def icon(self, name: str, color: Color, scale: int = UNIT) -> pygame.Surface:
        key = (name, color, scale)
        if key not in self._cache:
            self._cache[key] = pygame.transform.scale_by(self._paint(name, color), scale)
        return self._cache[key]

    def draw(
        self,
        screen: pygame.Surface,
        name: str,
        color: Color,
        pos: tuple[int, int],
        scale: int = UNIT,
    ) -> int:
        """Draw an icon and return its width."""
        image = self.icon(name, color, scale)
        screen.blit(image, pos)
        return image.get_width()

    @staticmethod
    def _paint(name: str, color: Color) -> pygame.Surface:
        inks = {"#": color, "+": shade(color, 1.35), "o": shade(color, 0.6)}
        dots = pygame.Surface((ICON_DOTS + 2, ICON_DOTS + 2), pygame.SRCALPHA)
        for y, row in enumerate(ICON_SHAPES[name].split("|")):
            for x, dot in enumerate(row):
                if dot in inks:
                    dots.set_at((x + 1, y + 1), inks[dot])
        ink = pygame.mask.from_surface(dots).to_surface(setcolor=OUTLINE, unsetcolor=(0, 0, 0, 0))
        out = pygame.Surface(dots.get_size(), pygame.SRCALPHA)
        for offset in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            out.blit(ink, offset)
        out.blit(dots, (0, 0))
        return out
