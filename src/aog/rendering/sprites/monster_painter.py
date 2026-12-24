"""
Classes or Structs:
    MonsterPainter: Paints each monster kind's placeholder sprite.

Purpose:
    This module gives every monster a recognisable silhouette.
    Rats, goblins, cultists, skeletons, dogs, the Deathadder and the Hunter all look different.
    Unused frost monsters are kept for future biomes.

Description:
    MonsterPainter maps monster keys to small drawing routines on a sixteen pixel canvas.
    Goblins reuse the BodyPainter, and archer and caster sprites come from CASTER_DRAWERS.
    The finished canvas is outlined and scaled to tile size, and unknown keys get a plain marker.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.rendering.constants import OUTLINE
from aog.rendering.sprites.body_painter import BodyPainter
from aog.rendering.sprites.caster_painter import CASTER_DRAWERS
from aog.rendering.sprites.cave_painter import CAVE_DRAWERS
from aog.rendering.sprites.deep_painter import DEEP_DRAWERS
from aog.rendering.sprites.pixel_canvas import canvas, finish, shade
from aog.rendering.sprites.warband_painter import WARBAND_DRAWERS

Draw = Callable[[pygame.Surface], None]


def _rat(s: pygame.Surface) -> None:
    pygame.draw.ellipse(s, (120, 100, 90), (3, 8, 10, 6))
    pygame.draw.circle(s, (120, 100, 90), (12, 10), 2)
    pygame.draw.line(s, (200, 140, 140), (3, 11), (0, 13))
    s.set_at((13, 9), (255, 60, 60))
    s.set_at((11, 7), (200, 140, 140))


def _goblin(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=(90, 160, 60), tunic=(110, 80, 40), legs=(70, 50, 30))
    for point in ((7, 4), (9, 4)):
        s.set_at(point, (255, 40, 40))
    for point in ((5, 3), (10, 3)):
        s.set_at(point, (90, 160, 60))
    pygame.draw.line(s, (200, 200, 210), (13, 6), (13, 10))


def _skeleton(s: pygame.Surface) -> None:
    bone = (225, 220, 200)
    pygame.draw.rect(s, bone, (6, 2, 4, 4))
    s.set_at((7, 3), OUTLINE)
    s.set_at((9, 3), OUTLINE)
    pygame.draw.line(s, bone, (8, 6), (8, 11))
    for y in (7, 9):
        pygame.draw.line(s, bone, (6, y), (10, y))
    for start, end in (
        ((5, 7), (4, 11)),
        ((11, 7), (12, 11)),
        ((7, 11), (6, 15)),
        ((9, 11), (10, 15)),
    ):
        pygame.draw.line(s, bone, start, end)
    pygame.draw.line(s, (150, 150, 160), (13, 4), (13, 12))


def _cultist(s: pygame.Surface) -> None:
    pygame.draw.polygon(s, (90, 40, 110), [(8, 2), (13, 15), (3, 15)])
    pygame.draw.rect(s, (40, 15, 50), (6, 4, 4, 3))
    s.set_at((7, 5), (255, 140, 40))
    s.set_at((9, 5), (255, 140, 40))
    pygame.draw.line(s, (200, 60, 40), (8, 9), (8, 13))


def _wolf(s: pygame.Surface) -> None:
    fur = (170, 180, 195)
    pygame.draw.ellipse(s, fur, (2, 7, 10, 5))
    pygame.draw.rect(s, fur, (10, 5, 4, 4))
    s.set_at((11, 4), fur)
    s.set_at((13, 4), fur)
    s.set_at((12, 6), (80, 200, 255))
    pygame.draw.line(s, fur, (2, 8), (0, 6))
    for x in (3, 5, 9, 11):
        pygame.draw.line(s, fur, (x, 12), (x, 14))


def _frost_wraith(s: pygame.Surface) -> None:
    body = (150, 220, 255, 200)
    pygame.draw.ellipse(s, body, (3, 1, 10, 10))
    pygame.draw.polygon(s, body, [(3, 7), (13, 7), (12, 15), (9, 12), (7, 15), (4, 12)])
    pygame.draw.rect(s, (20, 40, 80), (5, 4, 2, 2))
    pygame.draw.rect(s, (20, 40, 80), (9, 4, 2, 2))


def _dog(s: pygame.Surface) -> None:
    fur = (130, 95, 60)
    pygame.draw.ellipse(s, fur, (2, 8, 10, 4))
    pygame.draw.rect(s, fur, (10, 6, 4, 3))
    pygame.draw.rect(s, shade(fur, 0.7), (13, 7, 2, 2))
    s.set_at((10, 5), fur)
    s.set_at((11, 7), (255, 220, 80))
    pygame.draw.line(s, fur, (2, 9), (0, 7))
    for x in (3, 5, 9, 11):
        pygame.draw.line(s, shade(fur, 0.8), (x, 12), (x, 14))
    pygame.draw.line(s, (170, 30, 30), (5, 8), (10, 8))


def _deathadder(s: pygame.Surface) -> None:
    body = (70, 150, 60)
    pygame.draw.lines(s, body, False, [(2, 13), (5, 11), (8, 13), (11, 11), (12, 8), (10, 5)], 3)
    pygame.draw.ellipse(s, body, (8, 2, 6, 5))
    pygame.draw.lines(s, (200, 230, 90), False, [(3, 13), (5, 12), (8, 14)], 1)
    s.set_at((10, 3), (255, 40, 40))
    s.set_at((12, 3), (255, 40, 40))
    pygame.draw.line(s, (255, 90, 120), (11, 7), (11, 8))


def _hunter(s: pygame.Surface) -> None:
    cloak = (130, 30, 30)
    pygame.draw.polygon(s, shade(cloak, 0.7), [(2, 5), (14, 5), (15, 15), (1, 15)])
    pygame.draw.rect(s, (70, 55, 45), (3, 6, 10, 7))
    pygame.draw.rect(s, (60, 45, 35), (4, 12, 3, 4))
    pygame.draw.rect(s, (60, 45, 35), (9, 12, 3, 4))
    pygame.draw.rect(s, cloak, (5, 0, 6, 6))
    pygame.draw.rect(s, OUTLINE, (6, 2, 4, 3))
    s.set_at((7, 3), (255, 200, 80))
    s.set_at((9, 3), (255, 200, 80))
    pygame.draw.line(s, (190, 195, 205), (15, 0), (8, 13), 2)
    for i in range(3):
        s.set_at((14 - i * 2, 1 + i * 3), (240, 240, 250))
    pygame.draw.line(s, (110, 80, 50), (6, 11), (10, 15))


def _unknown(s: pygame.Surface) -> None:
    pygame.draw.circle(s, (200, 60, 200), (8, 8), 5)


class MonsterPainter:
    DRAWERS: dict[str, Draw] = {
        "rat": _rat,
        "goblin": _goblin,
        "skeleton": _skeleton,
        "cultist": _cultist,
        "wolf": _wolf,
        "frost_wraith": _frost_wraith,
        "dog": _dog,
        "deathadder": _deathadder,
        "hunter": _hunter,
        **CASTER_DRAWERS,
        **WARBAND_DRAWERS,
        **CAVE_DRAWERS,
        **DEEP_DRAWERS,
    }

    def paint(self, key: str) -> pygame.Surface:
        s = canvas()
        self.DRAWERS.get(key, _unknown)(s)
        return finish(s)
