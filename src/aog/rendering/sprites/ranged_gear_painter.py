"""
Classes or Structs:
    RangedGearPainter: Paints bows, crossbows, arrows and bolts as icons and as held weapons.

Purpose:
    This module gives ranged gear its own recognisable silhouettes.
    Bows are drawn as curved staves with a string, and crossbows as a stock with a cross prod.
    Arrow and bolt stacks show a small bundle of shafts tinted by their ammunition colour.

Description:
    RangedGearPainter is a set of static drawing routines on the shared sixteen pixel canvas.
    GearIconPainter calls the icon routines and WeaponPainter calls held for the character sprite.
    The SpriteAtlas outlines, scales and caches every surface these routines paint.
"""

from __future__ import annotations

import math

import pygame

from aog.content.item_template import ItemTemplate
from aog.core.types import Color
from aog.rendering.sprites.pixel_canvas import shade

STRING = (225, 220, 200)
HELD_STRING = (150, 145, 130)
SHAFT = (150, 115, 75)
STEEL = (180, 185, 195)
BOW_STYLES = ("bow", "longbow")
CROSSBOW_STYLES = ("crossbow", "arbalest")


class RangedGearPainter:
    @staticmethod
    def launcher_icon(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        if it.style in CROSSBOW_STYLES:
            pygame.draw.line(s, shade(c, 0.8), (3, 13), (11, 5), 3)
            pygame.draw.line(s, STEEL if it.style == "arbalest" else c, (4, 3), (14, 12), 2)
            pygame.draw.line(s, STRING, (5, 5), (12, 11))
            s.set_at((2, 14), shade(c, 0.6))
            return
        long = it.style == "longbow"
        rect = pygame.Rect(1, 0, 14, 16) if long else pygame.Rect(3, 1, 12, 14)
        pygame.draw.arc(s, c, rect, math.pi / 2 - 0.2, 3 * math.pi / 2 + 0.2, 2)
        top, bottom = (rect.centerx, rect.top), (rect.centerx, rect.bottom - 1)
        pygame.draw.line(s, STRING, top, bottom)
        pygame.draw.rect(s, shade(c, 0.6), (rect.left, rect.centery - 1, 2, 3))

    @staticmethod
    def ammo_icon(s: pygame.Surface, it: ItemTemplate) -> None:
        tip = it.color
        bolt = it.style == "bolt"
        for offset in (0, 3, 6):
            start, end = (2 + offset, 14), (9 + offset, 3 if not bolt else 5)
            pygame.draw.line(s, SHAFT, start, end)
            pygame.draw.rect(s, tip, (end[0] - 1, end[1] - 1, 3, 2))
            fletch = STEEL if bolt else STRING
            s.set_at((start[0], start[1] - 1), fletch)
            s.set_at((start[0] + 1, start[1]), fletch)

    @staticmethod
    def held(s: pygame.Surface, style: str, c: Color) -> bool:
        """Draw a launcher in the character's hands; False when the style is not ranged."""
        if style in BOW_STYLES:
            top = 0 if style == "longbow" else 2
            pygame.draw.line(s, HELD_STRING, (12, top + 1), (12, 13))
            pygame.draw.arc(s, c, (10, top, 6, 15 - top), -math.pi / 2, math.pi / 2, 2)
            return True
        if style in CROSSBOW_STYLES:
            pygame.draw.line(s, shade(c, 0.8), (9, 11), (15, 8), 2)
            pygame.draw.line(s, STEEL if style == "arbalest" else c, (12, 6), (15, 11))
            return True
        return False
