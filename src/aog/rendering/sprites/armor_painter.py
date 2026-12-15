"""
Classes or Structs:
    ArmorPainter: Paints worn armour, helmets, boots, gloves, belts and amulets onto a body.

Purpose:
    This module makes worn gear visible on the character.
    Each armour and helmet style has its own small shape.
    Colours come from the item template, so each item looks distinct.

Description:
    ArmorPainter has one static method per slot family drawing on a sixteen pixel canvas.
    Style strings such as chain, plate or horned select the shape.
    The HumanoidPainter calls these in a fixed layer order.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import OUTLINE
from aog.rendering.sprites.pixel_canvas import shade


class ArmorPainter:
    @staticmethod
    def armor(s: pygame.Surface, style: str, c: Color) -> None:
        if style == "cloth":
            pygame.draw.rect(s, c, (5, 7, 6, 5))
            pygame.draw.line(s, shade(c, 0.75), (8, 7), (8, 11))
        elif style == "chain":
            pygame.draw.rect(s, c, (4, 7, 8, 5))
            for x in range(4, 12, 2):
                for y in range(7, 12, 2):
                    s.set_at((x, y), shade(c, 0.72))
        elif style == "robe":
            pygame.draw.polygon(s, c, [(5, 7), (11, 7), (12, 14), (4, 14)])
            pygame.draw.line(s, shade(c, 1.4), (8, 7), (8, 13))
        elif style == "plate":
            pygame.draw.rect(s, c, (4, 7, 8, 5))
            pygame.draw.rect(s, shade(c, 1.2), (5, 7, 2, 4))
            pygame.draw.rect(s, c, (3, 7, 2, 2))
            pygame.draw.rect(s, c, (11, 7, 2, 2))

    @staticmethod
    def helmet(s: pygame.Surface, style: str, c: Color) -> None:
        if style == "hood":
            pygame.draw.rect(s, c, (5, 1, 6, 3))
            pygame.draw.rect(s, c, (5, 1, 1, 6))
            pygame.draw.rect(s, c, (10, 1, 1, 6))
        elif style in ("cap", "horned"):
            pygame.draw.rect(s, c, (5, 1, 6, 3))
            pygame.draw.line(s, shade(c, 1.3), (6, 1), (9, 1))
        elif style == "greathelm":
            pygame.draw.rect(s, c, (5, 1, 6, 6))
            pygame.draw.line(s, OUTLINE, (6, 4), (9, 4))
            pygame.draw.line(s, shade(c, 1.3), (6, 1), (9, 1))
        if style == "horned":
            for points in (((5, 2), (3, 1), (3, 0)), ((10, 2), (12, 1), (12, 0))):
                pygame.draw.lines(s, (240, 230, 200), False, points)
            pygame.draw.rect(s, (180, 140, 40), (5, 3, 6, 1))

    @staticmethod
    def boots(s: pygame.Surface, c: Color) -> None:
        pygame.draw.rect(s, c, (4, 13, 3, 2))
        pygame.draw.rect(s, c, (9, 13, 3, 2))

    @staticmethod
    def gloves(s: pygame.Surface, c: Color) -> None:
        pygame.draw.rect(s, c, (3, 10, 2, 2))
        pygame.draw.rect(s, c, (11, 10, 2, 2))

    @staticmethod
    def belt(s: pygame.Surface, c: Color) -> None:
        pygame.draw.line(s, c, (5, 11), (10, 11))
        s.set_at((8, 11), (220, 190, 80))

    @staticmethod
    def amulet(s: pygame.Surface, c: Color) -> None:
        s.set_at((7, 7), (200, 180, 120))
        s.set_at((9, 7), (200, 180, 120))
        s.set_at((8, 8), c)
