"""
Classes or Structs:
    None

Purpose:
    This module paints the placeholder sprites of monsters that shoot or cast spells.
    Archers carry bows and casters carry glowing staves in their school's colour.
    Keeping them apart keeps the main monster painter small.

Description:
    Each drawing is a plain function that paints onto a 16 by 16 pixel canvas.
    CASTER_DRAWERS maps monster keys to these functions for MonsterPainter to merge.
    The functions only draw, so they run on the main thread like every painter.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.core.types import Color
from aog.rendering.sprites.body_painter import BodyPainter

Draw = Callable[[pygame.Surface], None]


def _robe(s: pygame.Surface, robe: Color, hood: Color, eyes: Color) -> None:
    pygame.draw.polygon(s, robe, [(8, 2), (13, 15), (3, 15)])
    pygame.draw.rect(s, hood, (6, 4, 4, 3))
    s.set_at((7, 5), eyes)
    s.set_at((9, 5), eyes)


def _staff(s: pygame.Surface, glow: Color) -> None:
    pygame.draw.line(s, (120, 85, 50), (13, 4), (13, 15))
    pygame.draw.circle(s, glow, (13, 3), 2)


def _goblin_archer(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=(90, 160, 60), tunic=(70, 100, 50), legs=(70, 50, 30))
    for point in ((7, 4), (9, 4)):
        s.set_at(point, (255, 40, 40))
    pygame.draw.arc(s, (150, 110, 60), (10, 3, 6, 10), -1.4, 1.4, 1)
    pygame.draw.line(s, (220, 220, 210), (13, 3), (13, 12))


def _bog_witch(s: pygame.Surface) -> None:
    _robe(s, (60, 90, 50), (30, 50, 25), (180, 255, 90))
    _staff(s, (120, 220, 70))


def _pyromancer(s: pygame.Surface) -> None:
    _robe(s, (140, 40, 50), (60, 15, 25), (255, 160, 40))
    _staff(s, (255, 130, 40))


def _frost_shaman(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=(190, 210, 230), tunic=(80, 120, 170), legs=(60, 70, 90))
    _staff(s, (150, 220, 255))


def _storm_caller(s: pygame.Surface) -> None:
    _robe(s, (70, 70, 120), (30, 30, 60), (250, 240, 140))
    _staff(s, (250, 240, 140))
    s.set_at((12, 1), (255, 255, 255))


CASTER_DRAWERS: dict[str, Draw] = {
    "goblin_archer": _goblin_archer,
    "bog_witch": _bog_witch,
    "pyromancer": _pyromancer,
    "frost_shaman": _frost_shaman,
    "storm_caller": _storm_caller,
}
