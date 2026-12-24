"""
Classes or Structs:
    None (draw functions and their lookup table).

Purpose:
    This module draws the deadlier monsters of the deep Dungeon.
    Their size, weapons and colours tell them apart from the common orcs and skeletons.
    A fallen Bone Knight gets its own picture, so the player knows what to hit.

Description:
    Each drawer paints one sixteen pixel sprite on the canvas it is given.
    DEEP_DRAWERS maps monster keys to drawers and is merged into the MonsterPainter table.
    SpriteAtlas scales the sprites up and adds nothing else.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.core.types import Color
from aog.rendering.constants import OUTLINE
from aog.rendering.sprites.pixel_canvas import shade
from aog.rendering.sprites.warband_painter import ORC, TUSK, YELLOW_EYE

Draw = Callable[[pygame.Surface], None]
BONE: Color = (225, 220, 200)
STEEL: Color = (120, 130, 150)
SOUL: Color = (120, 200, 255)
OGRE: Color = (190, 140, 105)
WARPAINT: Color = (200, 40, 40)
AXE: Color = (195, 200, 210)


def _reaver(s: pygame.Surface) -> None:
    for x in (4, 9):
        pygame.draw.rect(s, (55, 40, 35), (x, 12, 3, 4))
    pygame.draw.rect(s, (110, 35, 35), (3, 6, 10, 6))
    pygame.draw.rect(s, shade(ORC, 0.85), (1, 7, 2, 5))
    pygame.draw.rect(s, shade(ORC, 0.85), (13, 7, 2, 5))
    pygame.draw.rect(s, shade(ORC, 0.85), (5, 1, 6, 5))
    pygame.draw.line(s, WARPAINT, (5, 2), (10, 2))
    for point in ((7, 3), (9, 3)):
        s.set_at(point, YELLOW_EYE)
    pygame.draw.line(s, TUSK, (4, 1), (3, 0))
    pygame.draw.line(s, TUSK, (11, 1), (12, 0))
    for x, edge in ((1, 0), (14, 14)):
        pygame.draw.line(s, (110, 80, 50), (x, 5), (x, 14))
        pygame.draw.rect(s, AXE, (edge, 4, 2, 4))


def _bone_knight(s: pygame.Surface) -> None:
    for x in (5, 10):
        pygame.draw.line(s, BONE, (x, 11), (x, 15))
    pygame.draw.rect(s, STEEL, (4, 6, 8, 6))
    pygame.draw.rect(s, shade(STEEL, 0.65), (4, 9, 8, 1))
    pygame.draw.rect(s, shade(STEEL, 1.25), (3, 6, 2, 2))
    pygame.draw.rect(s, shade(STEEL, 1.25), (11, 6, 2, 2))
    pygame.draw.rect(s, BONE, (6, 2, 4, 4))
    pygame.draw.rect(s, STEEL, (5, 0, 6, 2))
    for point in ((7, 3), (9, 3)):
        s.set_at(point, SOUL)
    pygame.draw.line(s, AXE, (14, 1), (14, 11))
    pygame.draw.line(s, (140, 110, 60), (13, 10), (15, 10))


def _bone_pile(s: pygame.Surface) -> None:
    pygame.draw.ellipse(s, shade(BONE, 0.6), (2, 12, 12, 4))
    for start, end in (((2, 13), (7, 11)), ((6, 14), (13, 12)), ((9, 11), (13, 14))):
        pygame.draw.line(s, BONE, start, end)
    pygame.draw.rect(s, STEEL, (9, 12, 4, 3))
    pygame.draw.rect(s, BONE, (4, 9, 4, 4))
    s.set_at((5, 10), SOUL)
    s.set_at((7, 10), SOUL)
    s.set_at((6, 12), OUTLINE)


def _ogre(s: pygame.Surface) -> None:
    dark = shade(OGRE, 0.75)
    pygame.draw.rect(s, dark, (4, 12, 3, 4))
    pygame.draw.rect(s, dark, (9, 12, 3, 4))
    pygame.draw.ellipse(s, OGRE, (2, 4, 12, 10))
    pygame.draw.ellipse(s, shade(OGRE, 1.15), (5, 7, 6, 5))
    pygame.draw.rect(s, OGRE, (0, 5, 3, 7))
    pygame.draw.rect(s, OGRE, (13, 5, 3, 7))
    pygame.draw.rect(s, dark, (0, 11, 3, 3))
    pygame.draw.rect(s, dark, (13, 11, 3, 3))
    pygame.draw.rect(s, OGRE, (6, 1, 4, 4))
    pygame.draw.line(s, dark, (6, 2), (9, 2))
    for point in ((7, 3), (9, 3)):
        s.set_at(point, YELLOW_EYE)
    s.set_at((6, 5), TUSK)
    s.set_at((9, 5), TUSK)
    pygame.draw.rect(s, (90, 65, 45), (4, 11, 8, 2))


DEEP_DRAWERS: dict[str, Draw] = {
    "orc_reaver": _reaver,
    "bone_knight": _bone_knight,
    "bone_pile": _bone_pile,
    "ogre": _ogre,
}
