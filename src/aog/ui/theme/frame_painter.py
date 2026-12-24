"""
Classes or Structs:
    FramePainter: Paints brass-framed glass panels, slots, bars and dividers.

Purpose:
    This module gives every panel the same brass and night-glass body.
    Text on a solid panel stays readable whatever the map shows behind it.
    Frames of any size share the same corners, so windows look built by one clockmaker.

Description:
    Panels are drawn on the two pixel art grid and cached by size and style (Flyweight pattern).
    Windows get stepped corners with rivets, and dividers carry a small hourglass in the middle.
    Bars are drawn directly each frame because their length changes all the time.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.theme.constants import (
    BRASS,
    BRASS_DARK,
    BRASS_LIGHT,
    GLASS,
    GLASS_EDGE,
    GLASS_LIFT,
    OUTLINE,
    UNIT,
)

PLATE_ALPHA = 228
CUT = 2


class FramePainter:
    def __init__(self) -> None:
        self._cache: dict[tuple, pygame.Surface] = {}

    def plate(self, screen: pygame.Surface, rect: pygame.Rect) -> None:
        """A light panel for the playing screen; the map glows through a little."""
        self._blit(screen, rect, "plate")

    def window(self, screen: pygame.Surface, rect: pygame.Rect) -> None:
        """A heavy, solid frame for full windows and menu cards."""
        self._blit(screen, rect, "window")

    def quiet(self, screen: pygame.Surface, rect: pygame.Rect) -> None:
        """A window without shine, for choices that are not selected."""
        self._blit(screen, rect, "quiet")

    @staticmethod
    def dim(screen: pygame.Surface, color: tuple[int, int, int, int]) -> None:
        """Darken everything drawn so far."""
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill(color)
        screen.blit(shade, (0, 0))

    @staticmethod
    def slot(
        screen: pygame.Surface,
        rect: pygame.Rect,
        border: Color = GLASS_EDGE,
        hover: bool = False,
        fill: Color = GLASS,
    ) -> None:
        """A sunken square for an item or an ability."""
        pygame.draw.rect(screen, OUTLINE, rect)
        pygame.draw.rect(screen, border, rect.inflate(-UNIT * 2, 0), UNIT)
        pygame.draw.rect(screen, border, rect.inflate(0, -UNIT * 2), UNIT)
        inner = rect.inflate(-UNIT * 2, -UNIT * 2)
        pygame.draw.rect(screen, GLASS_LIFT if hover else fill, inner)
        screen.fill(OUTLINE, (inner.x, inner.y, inner.w, UNIT))

    @staticmethod
    def bar(
        screen: pygame.Surface, rect: pygame.Rect, fraction: float, color: Color, back: Color
    ) -> None:
        """A glass tube filled from the left."""
        pygame.draw.rect(screen, OUTLINE, rect.inflate(UNIT * 2, UNIT * 4))
        pygame.draw.rect(screen, BRASS, rect.inflate(UNIT * 4, 0))
        pygame.draw.rect(screen, OUTLINE, rect.inflate(UNIT * 2, 0))
        pygame.draw.rect(screen, back, rect)
        filled = int(rect.w * max(0.0, min(1.0, fraction))) // UNIT * UNIT
        if filled <= 0:
            return
        light = tuple(min(255, c + 60) for c in color)
        dark = tuple(c * 2 // 3 for c in color)
        pygame.draw.rect(screen, color, (rect.x, rect.y, filled, rect.h))
        pygame.draw.rect(screen, light, (rect.x, rect.y, filled, UNIT))
        pygame.draw.rect(screen, dark, (rect.x, rect.bottom - UNIT, filled, UNIT))

    @staticmethod
    def divider(screen: pygame.Surface, x: int, y: int, width: int) -> None:
        """A thin brass rule with an hourglass knot in the middle."""
        screen.fill(BRASS_DARK, (x, y, width, UNIT))
        middle = x + width // 2 // UNIT * UNIT
        for step, half in enumerate((3, 2, 1, 2, 3)):
            screen.fill(
                BRASS_LIGHT if step < 2 else BRASS,
                (middle - half * UNIT, y + (step - 2) * UNIT, half * 2 * UNIT, UNIT),
            )

    def _blit(self, screen: pygame.Surface, rect: pygame.Rect, style: str) -> None:
        key = (rect.w, rect.h, style)
        if key not in self._cache:
            self._cache[key] = self._paint(rect.w // UNIT, rect.h // UNIT, style)
        screen.blit(self._cache[key], rect.topleft)

    @staticmethod
    def _paint(w: int, h: int, style: str) -> pygame.Surface:
        art = pygame.Surface((w, h), pygame.SRCALPHA)
        quiet = style == "quiet"
        light, middle = (GLASS_EDGE, GLASS_EDGE) if quiet else (BRASS_LIGHT, BRASS)
        dark = GLASS_LIFT if quiet else BRASS_DARK
        alpha = PLATE_ALPHA if style == "plate" else 255
        art.fill(OUTLINE)
        pygame.draw.rect(art, middle, (1, 1, w - 2, h - 2))
        art.fill(light, (1, 1, w - 2, 1))
        art.fill(dark, (1, h - 2, w - 2, 1))
        if style == "plate":
            inset = 2
        else:
            pygame.draw.rect(art, dark, (2, 2, w - 4, h - 4))
            inset = 3
        pygame.draw.rect(art, OUTLINE, (inset, inset, w - inset * 2, h - inset * 2))
        body = (inset + 1, inset + 1, w - inset * 2 - 2, h - inset * 2 - 2)
        art.fill((*GLASS, alpha), body)
        art.fill((*GLASS_LIFT, alpha), (body[0], body[1], body[2], 1))
        FramePainter._cut_corners(art, w, h, light, dark, style != "plate")
        return pygame.transform.scale_by(art, UNIT)

    @staticmethod
    def _cut_corners(
        art: pygame.Surface, w: int, h: int, light: Color, dark: Color, rivets: bool
    ) -> None:
        for right in (False, True):
            for bottom in (False, True):

                def place(x: int, y: int, r: bool = right, b: bool = bottom) -> tuple[int, int]:
                    return (w - 1 - x if r else x), (h - 1 - y if b else y)

                for x, y in ((0, 0), (1, 0), (0, 1)):
                    art.set_at(place(x, y), (0, 0, 0, 0))
                art.set_at(place(1, 1), OUTLINE)
                if not rivets:
                    continue
                for x in range(2, 9):
                    for y in range(2, 9):
                        if x + y <= 10:
                            edge = x + y == 10
                            art.set_at(place(x, y), OUTLINE if edge else dark)
                for x, y in ((3, 3), (4, 3), (3, 4), (4, 4)):
                    art.set_at(place(x, y), light)
