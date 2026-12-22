"""
Classes or Structs:
    WeaponPainter: Paints held weapons and off-hand items onto a body.

Purpose:
    This module shows what the character holds in each hand.
    Swords, daggers, axes, maces and the big two-handers each have their own silhouette.
    Shields and tomes appear on the off-hand side.

Description:
    WeaponPainter draws a weapon on a separate canvas so it can be mirrored into the off hand.
    Two-handed styles are drawn across the body, and RangedGearPainter draws bows and crossbows.
    Off-hand styles are drawn straight onto the body canvas.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.sprites.pixel_canvas import canvas, shade
from aog.rendering.sprites.ranged_gear_painter import RangedGearPainter

HANDLE = (120, 85, 50)
GUARD = (110, 80, 50)
POMMEL = (90, 60, 40)


class WeaponPainter:
    @staticmethod
    def weapon(s: pygame.Surface, style: str, c: Color, off_hand: bool = False) -> None:
        w = canvas()
        if RangedGearPainter.held(w, style, c):
            pass
        elif style == "sword":
            pygame.draw.line(w, c, (13, 2), (13, 9))
            pygame.draw.line(w, GUARD, (12, 9), (14, 9))
            w.set_at((13, 10), POMMEL)
        elif style == "dagger":
            pygame.draw.line(w, c, (13, 6), (13, 9))
            pygame.draw.line(w, GUARD, (12, 10), (14, 10))
            w.set_at((13, 11), POMMEL)
        elif style == "axe":
            pygame.draw.line(w, HANDLE, (13, 3), (13, 12))
            pygame.draw.polygon(w, c, [(13, 2), (15, 1), (15, 6), (13, 5)])
        elif style == "mace":
            pygame.draw.line(w, HANDLE, (13, 5), (13, 12))
            pygame.draw.rect(w, c, (12, 2, 3, 3))
            w.set_at((13, 1), shade(c, 1.25))
        elif style == "greatsword":
            pygame.draw.line(w, c, (14, 0), (6, 11), 2)
            pygame.draw.line(w, GUARD, (4, 9), (8, 13))
            pygame.draw.line(w, POMMEL, (5, 12), (3, 14))
        elif style == "warhammer":
            pygame.draw.line(w, HANDLE, (13, 1), (6, 13))
            pygame.draw.rect(w, c, (11, 0, 5, 3))
        elif style == "greataxe":
            pygame.draw.line(w, HANDLE, (13, 1), (6, 13))
            pygame.draw.polygon(w, c, [(12, 0), (16, 0), (16, 6), (13, 4)])
            pygame.draw.polygon(w, shade(c, 1.3), [(14, 1), (15, 1), (15, 4)])
        if off_hand:
            w = pygame.transform.flip(w, True, False)
        s.blit(w, (0, 0))

    @staticmethod
    def off_hand(s: pygame.Surface, style: str, c: Color) -> None:
        if style == "buckler":
            pygame.draw.circle(s, c, (3, 10), 2)
            s.set_at((3, 10), (200, 200, 210))
        elif style == "kite":
            pygame.draw.polygon(s, c, [(1, 7), (5, 7), (5, 11), (3, 14), (1, 11)])
            pygame.draw.line(s, (220, 190, 60), (3, 8), (3, 12))
        elif style == "tower":
            pygame.draw.rect(s, c, (0, 6, 5, 9))
            pygame.draw.rect(s, shade(c, 1.3), (1, 7, 3, 1))
        elif style == "tome":
            pygame.draw.rect(s, c, (1, 9, 4, 4))
            pygame.draw.line(s, (230, 220, 190), (2, 9), (2, 12))
