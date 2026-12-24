"""
Classes or Structs:
    None (drawing functions for the Dungeon's bats, slimes, bomber, shaman and chainman).

Purpose:
    This module gives the newer Dungeon monsters their own look.
    Goblins and orcs keep the skin of their kin, so the player knows whose side they are on.
    Each one carries the tool that explains what it does.

Description:
    Every drawer paints one sixteen pixel sprite on the surface it receives.
    CAVE_DRAWERS maps monster keys to these functions for MonsterPainter to merge.
    The functions run once per monster because SpriteAtlas caches the results.
"""
from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.core.types import Color
from aog.rendering.sprites.body_painter import BodyPainter
from aog.rendering.sprites.pixel_canvas import shade
from aog.rendering.sprites.warband_painter import GOBLIN, ORC, RED_EYE, TUSK

Draw = Callable[[pygame.Surface], None]
BAT: Color = (105, 80, 120)
SLIME: Color = (95, 190, 85)
CHAIN: Color = (185, 190, 200)


def _bat(s: pygame.Surface) -> None:
    wing = shade(BAT, 0.75)
    pygame.draw.polygon(s, wing, [(7, 6), (3, 3), (0, 8), (3, 8), (4, 10), (7, 9)])
    pygame.draw.polygon(s, wing, [(9, 6), (13, 3), (15, 8), (13, 8), (12, 10), (9, 9)])
    pygame.draw.ellipse(s, BAT, (6, 5, 5, 7))
    s.set_at((6, 4), BAT)
    s.set_at((10, 4), BAT)
    s.set_at((7, 7), RED_EYE)
    s.set_at((9, 7), RED_EYE)


def _blob(s: pygame.Surface, box: tuple[int, int, int, int], eye_y: int) -> None:
    x, y, w, h = box
    pygame.draw.ellipse(s, SLIME, box)
    pygame.draw.rect(s, SLIME, (x, y + h // 2, w, h // 2))
    pygame.draw.rect(s, shade(SLIME, 0.7), (x, y + h - 1, w, 1))
    pygame.draw.rect(s, shade(SLIME, 1.35), (x + 2, y + 2, 2, 1))
    s.set_at((7, eye_y), (20, 50, 25))
    s.set_at((10, eye_y), (20, 50, 25))


def _slime(s: pygame.Surface) -> None:
    _blob(s, (2, 4, 12, 11), 9)


def _small_slime(s: pygame.Surface) -> None:
    _blob(s, (5, 9, 7, 6), 12)


def _bomber(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=GOBLIN, tunic=(150, 85, 40), legs=(70, 50, 30))
    pygame.draw.rect(s, (90, 60, 35), (5, 1, 6, 2))
    s.set_at((7, 4), RED_EYE)
    s.set_at((9, 4), RED_EYE)
    pygame.draw.circle(s, (45, 45, 55), (13, 6), 2)
    s.set_at((13, 3), (170, 130, 80))
    s.set_at((14, 2), (255, 200, 70))


def _shaman(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=GOBLIN, tunic=(75, 70, 120), legs=(60, 55, 90))
    for x, color in ((6, (200, 70, 60)), (8, (235, 215, 120)), (10, (80, 150, 200))):
        pygame.draw.line(s, color, (x, 0), (x, 1))
    s.set_at((7, 4), (150, 240, 255))
    s.set_at((9, 4), (150, 240, 255))
    pygame.draw.line(s, (120, 85, 50), (13, 3), (13, 15))
    pygame.draw.rect(s, TUSK, (12, 1, 3, 3))
    s.set_at((13, 2), (40, 30, 40))


def _chainman(s: pygame.Surface) -> None:
    BodyPainter.body(s, skin=ORC, tunic=(85, 80, 85), legs=(60, 45, 35))
    s.set_at((7, 4), RED_EYE)
    s.set_at((9, 4), RED_EYE)
    s.set_at((6, 6), TUSK)
    s.set_at((9, 6), TUSK)
    for x, y in ((5, 7), (7, 8), (9, 9), (11, 10), (13, 11), (14, 13)):
        s.set_at((x, y), CHAIN)
        s.set_at((x + 1, y), shade(CHAIN, 0.7))
    pygame.draw.arc(s, CHAIN, (1, 9, 5, 6), 2.6, 6.2, 1)
    pygame.draw.line(s, CHAIN, (5, 9), (5, 12))


CAVE_DRAWERS: dict[str, Draw] = {
    "cave_bat": _bat,
    "slime": _slime,
    "small_slime": _small_slime,
    "goblin_bomber": _bomber,
    "goblin_shaman": _shaman,
    "orc_chainman": _chainman,
}
