"""
Classes or Structs:
    None

Purpose:
    This module draws the goblins and orcs that fight in packs, and the troll.
    Each needs its own outline, because the player must pick the right target at a glance.
    Splitting them off keeps the monster painter short.

Description:
    Every function paints one monster on a sixteen pixel canvas with plain pygame shapes.
    WARBAND_DRAWERS maps monster keys to these functions for MonsterPainter to merge.
    Sprites are painted once on the main thread and cached by the SpriteAtlas.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.core.types import Color
from aog.rendering.sprites.body_painter import BodyPainter
from aog.rendering.sprites.pixel_canvas import shade

Draw = Callable[[pygame.Surface], None]
GOBLIN: Color = (90, 160, 60)
ORC: Color = (105, 125, 70)
TROLL: Color = (95, 125, 120)
TUSK: Color = (235, 230, 205)
RED_EYE: Color = (255, 40, 40)
YELLOW_EYE: Color = (255, 210, 70)
GOLD: Color = (240, 200, 80)


def _eyes(s: pygame.Surface, color: Color, y: int = 4) -> None:
    s.set_at((7, y), color)
    s.set_at((9, y), color)


def _shieldbearer(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=GOBLIN, tunic=(95, 95, 105), legs=(70, 50, 30))
    pygame.draw.rect(s, (140, 140, 150), (5, 1, 6, 2))
    _eyes(s, RED_EYE)
    pygame.draw.rect(s, (120, 80, 45), (1, 6, 5, 8))
    pygame.draw.rect(s, (205, 175, 105), (1, 6, 5, 8), 1)
    pygame.draw.rect(s, (205, 175, 105), (3, 9, 1, 2))


def _pickpocket(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=GOBLIN, tunic=(60, 55, 75), legs=(45, 40, 55))
    pygame.draw.rect(s, (60, 55, 75), (5, 1, 6, 2))
    pygame.draw.rect(s, (60, 55, 75), (6, 5, 4, 2))
    _eyes(s, YELLOW_EYE)
    pygame.draw.circle(s, (165, 125, 70), (12, 11), 2)
    s.set_at((12, 8), (120, 85, 45))


def _orc(s: pygame.Surface) -> None:
    pygame.draw.rect(s, (60, 45, 35), (4, 12, 3, 4))
    pygame.draw.rect(s, (60, 45, 35), (9, 12, 3, 4))
    pygame.draw.rect(s, (95, 65, 45), (3, 6, 10, 6))
    pygame.draw.rect(s, ORC, (1, 7, 2, 5))
    pygame.draw.rect(s, ORC, (13, 7, 2, 5))
    pygame.draw.rect(s, ORC, (5, 1, 6, 5))
    _eyes(s, RED_EYE, 3)
    s.set_at((6, 5), TUSK)
    s.set_at((10, 5), TUSK)
    pygame.draw.line(s, (110, 80, 50), (14, 3), (14, 13))
    pygame.draw.rect(s, (175, 180, 190), (12, 2, 3, 4))


def _orc_drummer(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=ORC, tunic=(140, 60, 45), legs=(60, 45, 35))
    _eyes(s, RED_EYE)
    s.set_at((6, 6), TUSK)
    s.set_at((9, 6), TUSK)
    pygame.draw.rect(s, (120, 70, 40), (4, 9, 8, 5))
    pygame.draw.ellipse(s, (225, 205, 170), (4, 7, 8, 4))
    pygame.draw.line(s, (170, 130, 80), (2, 5), (5, 8))
    pygame.draw.line(s, (170, 130, 80), (13, 5), (10, 8))


def _troll(s: pygame.Surface) -> None:
    dark = shade(TROLL, 0.75)
    pygame.draw.rect(s, dark, (4, 11, 3, 5))
    pygame.draw.rect(s, dark, (9, 11, 3, 5))
    pygame.draw.ellipse(s, TROLL, (2, 4, 12, 9))
    pygame.draw.rect(s, TROLL, (0, 6, 3, 8))
    pygame.draw.rect(s, TROLL, (13, 6, 3, 8))
    pygame.draw.rect(s, TROLL, (6, 1, 5, 5))
    pygame.draw.rect(s, dark, (8, 3, 1, 3))
    _eyes(s, YELLOW_EYE, 3)
    pygame.draw.rect(s, (95, 70, 45), (5, 11, 6, 2))
    for point in ((4, 7), (11, 8), (6, 9)):
        s.set_at(point, dark)


def _grumhold(s: pygame.Surface) -> None:
    _troll(s)
    pygame.draw.rect(s, (120, 45, 45), (4, 8, 8, 4))
    pygame.draw.rect(s, GOLD, (6, 0, 5, 2))
    s.set_at((7, 0), shade(GOLD, 0.6))
    s.set_at((9, 0), shade(GOLD, 0.6))
    pygame.draw.line(s, (95, 65, 40), (15, 6), (15, 14))
    pygame.draw.rect(s, (125, 88, 55), (13, 1, 3, 6))
    s.set_at((13, 3), TUSK)


WARBAND_DRAWERS: dict[str, Draw] = {
    "goblin_shieldbearer": _shieldbearer,
    "goblin_pickpocket": _pickpocket,
    "orc": _orc,
    "orc_drummer": _orc_drummer,
    "troll": _troll,
    "grumhold": _grumhold,
}
