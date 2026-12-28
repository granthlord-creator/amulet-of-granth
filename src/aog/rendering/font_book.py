"""
Classes or Structs:
    FontBook: Cache of pixel fonts by text size.

Purpose:
    This module makes sure each letter size is prepared only once.
    Every panel, overlay and floating number draws text in several sizes.
    Sharing the fonts, and the strings they remember, keeps frames smooth.

Description:
    FontBook implements the Flyweight pattern with a dictionary keyed by pixel scale.
    It maps the point sizes used by callers to the nearest whole-number PixelFont scale.
    It must only be used on the main thread, like all drawing.
"""

from __future__ import annotations

from aog.rendering.constants import FONT_SCALES
from aog.rendering.pixel_font import PixelFont


class FontBook:
    def __init__(self) -> None:
        self._fonts: dict[int, PixelFont] = {}

    @staticmethod
    def scale_for(size: int) -> int:
        """The dot size used for a point size; letters are seven dots tall."""
        return next(scale for largest, scale in FONT_SCALES if size <= largest)

    def get(self, size: int) -> PixelFont:
        scale = self.scale_for(size)
        if scale not in self._fonts:
            self._fonts[scale] = PixelFont(scale)
        return self._fonts[scale]

    def fitting(self, text: str, sizes: tuple[int, ...], width: int) -> int:
        """The first size at which the text fits, or the last one when none does."""
        return next((size for size in sizes if self.width(text, size) <= width), sizes[-1])

    def width(self, text: str, size: int) -> int:
        return self.get(size).size(text)[0]
