"""
Classes or Structs:
    None (functions that fit colours to the grim look).

Purpose:
    Item and class colours were picked for bright flat shapes.
    These functions quiet them down and bend their shadows towards violet.
    Every painter uses them, so heroes, gear and walls belong to one world.

Description:
    Muted takes some strength out of a colour, and cool darkens it with a violet drift.
    Material_ramp gives the dark, middle and light shade that a gear drawing needs.
    Repaint swaps exact colours on a small surface.
"""

from __future__ import annotations

import colorsys

import pygame

from aog.core.types import Color
from aog.rendering.sprites.pixel_canvas import shade

VIOLET: Color = (44, 34, 66)
PLUM: Color = (70, 40, 70)
CANDLE: Color = (255, 250, 235)
# The three neutral greys on the gear sheet that stand for any material.
DARK_GREY: Color = (96, 96, 96)
MIDDLE_GREY: Color = (160, 160, 160)
LIGHT_GREY: Color = (224, 224, 224)


def mixed(first: Color, second: Color, share: float) -> Color:
    red, green, blue = (round(a + (b - a) * share) for a, b in zip(first, second))
    return red, green, blue


def muted(color: Color) -> Color:
    hue, strength, light = colorsys.rgb_to_hsv(*(part / 255 for part in color))
    red, green, blue = colorsys.hsv_to_rgb(hue, strength * 0.82, light**1.15 * 0.94)
    return int(red * 255), int(green * 255), int(blue * 255)


def cool(color: Color, factor: float) -> Color:
    """A darker shade whose shadow drifts towards violet."""
    dark = shade(color, factor)
    return mixed(dark, VIOLET, (1 - factor) * 0.35) if factor < 1 else dark


def material_ramp(color: Color) -> dict[Color, Color]:
    return {
        DARK_GREY: mixed(color, PLUM, 0.42),
        MIDDLE_GREY: color,
        LIGHT_GREY: mixed(color, CANDLE, 0.45),
    }


def repaint(surface: pygame.Surface, swaps: dict[Color, Color]) -> pygame.Surface:
    for x in range(surface.get_width()):
        for y in range(surface.get_height()):
            red, green, blue, alpha = surface.get_at((x, y))
            if alpha and (red, green, blue) in swaps:
                surface.set_at((x, y), (*swaps[red, green, blue], alpha))
    return surface
