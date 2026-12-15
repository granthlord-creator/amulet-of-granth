"""
Classes or Structs:
    BodyPainter: Paints the bare humanoid body and the cape that hangs behind it.

Purpose:
    This module draws the base figure that the player and goblins share.
    Skin, tunic and legs can be recoloured, so one shape serves several characters.
    Capes are painted before the body so they hang behind it.

Description:
    BodyPainter has static methods that draw rectangles on a sixteen pixel canvas.
    The body includes two dark pixels for eyes.
    The HumanoidPainter calls it first and then layers gear on top.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import OUTLINE, SKIN
from aog.rendering.sprites.pixel_canvas import shade


class BodyPainter:
    @staticmethod
    def body(
        surface: pygame.Surface,
        skin: Color = SKIN,
        tunic: Color = (90, 70, 50),
        legs: Color = (60, 45, 35),
    ) -> None:
        pygame.draw.rect(surface, legs, (5, 12, 2, 3))
        pygame.draw.rect(surface, legs, (9, 12, 2, 3))
        pygame.draw.rect(surface, tunic, (5, 7, 6, 5))
        pygame.draw.rect(surface, skin, (3, 8, 2, 3))
        pygame.draw.rect(surface, skin, (11, 8, 2, 3))
        pygame.draw.rect(surface, skin, (6, 2, 4, 5))
        surface.set_at((7, 4), OUTLINE)
        surface.set_at((9, 4), OUTLINE)

    @staticmethod
    def cape(surface: pygame.Surface, color: Color) -> None:
        pygame.draw.polygon(surface, shade(color, 0.8), [(4, 7), (12, 7), (13, 14), (3, 14)])
