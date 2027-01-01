"""
Classes or Structs:
    HourglassPainter: Paints pixel hourglasses of any size with running sand.

Purpose:
    This module draws the hourglass, the symbol of the whole game.
    Players read their Sands of Time from it, and menus use a large one as their centrepiece.
    One painter keeps the small and the large glasses clearly the same object.

Description:
    The glass shape is computed row by row, so any width and height works.
    The fill value moves sand from the top bulb to the bottom one, and phase animates the stream.
    Pictures are cached by rounded fill, phase and colour (Flyweight pattern).
"""

from __future__ import annotations

import math

import pygame

from aog.core.types import Color
from aog.ui.theme.constants import (
    BRASS,
    BRASS_DARK,
    BRASS_LIGHT,
    GLASS_LIFT,
    OUTLINE,
    SAND,
    SAND_DARK,
    UNIT,
)

GLASS_LINE = (150, 170, 210)
GLASS_SHINE = (226, 238, 255)
TALL = 24
FULL_SHARE = 0.8
FILL_STEPS = 48
STREAM_PHASES = 3
CACHE_LIMIT = 512


class HourglassPainter:
    def __init__(self) -> None:
        self._cache: dict[tuple, pygame.Surface] = {}

    def glass(
        self,
        width: int,
        height: int,
        fill: float,
        phase: int = 0,
        scale: int = UNIT,
        sand: Color = SAND,
        broken: bool = False,
    ) -> pygame.Surface:
        """An hourglass of width by height art pixels; fill 1 means all sand is on top."""
        step = round(max(0.0, min(1.0, fill)) * FILL_STEPS)
        key = (width, height, step, phase % STREAM_PHASES, scale, sand, broken)
        if key not in self._cache:
            if len(self._cache) >= CACHE_LIMIT:
                self._cache.clear()
            art = self._paint(width, height, step / FILL_STEPS, key[3], sand, broken)
            self._cache[key] = pygame.transform.scale_by(art, scale)
        return self._cache[key]

    @classmethod
    def layers(cls, width: int, height: int) -> tuple[pygame.Surface, pygame.Surface]:
        """A large glass without sand: what lies behind the sand, and what lies before it."""
        plate, rows, middle = 4, height - 8, width // 2
        widest = middle - 3
        back = pygame.Surface((width, height), pygame.SRCALPHA)
        front = back.copy()
        for row in range(rows):
            half, y = cls.half_width(row, rows, widest), plate + row
            back.fill((*GLASS_LIFT, 210), (middle - half + 1, y, half * 2 - 1, 1))
            front.set_at((middle - half, y), GLASS_LINE)
            front.set_at((middle + half, y), GLASS_LINE)
        cls._shine(front, middle, plate, rows, widest)
        cls._plates(front, width, height, plate)
        return back, front

    @staticmethod
    def half_width(row: int, rows: int, widest: int) -> int:
        """How far the glass reaches from the middle on one row."""
        distance = abs(row - (rows - 1) / 2) / ((rows - 1) / 2)
        curve = math.sin(min(1.0, distance * 1.45) * math.pi / 2)
        half = max(1, min(widest, round(curve * widest)))
        return half - 1 if rows > TALL and row in (0, rows - 1) else half

    def _paint(
        self, w: int, h: int, fill: float, phase: int, sand: Color, broken: bool
    ) -> pygame.Surface:
        art = pygame.Surface((w, h), pygame.SRCALPHA)
        plate = 4 if h > TALL else 2
        rows, middle = h - plate * 2, w // 2
        widest = middle - (3 if h > TALL else 1)
        bulb = rows // 2
        moved = 0.0 if broken else fill
        top_sand = round(moved * bulb * FULL_SHARE)
        low_sand = round((1 - moved) * bulb * FULL_SHARE)
        dark = tuple(c * 3 // 4 for c in sand) if sand != SAND else SAND_DARK
        for row in range(rows):
            half, y = self.half_width(row, rows, widest), plate + row
            if half > 1:
                art.fill((*GLASS_LIFT, 210), (middle - half + 1, y, half * 2 - 1, 1))
            inner = half - 1
            if bulb - top_sand <= row < bulb:
                self._sand_row(art, middle, y, inner, sand, dark, row == bulb - top_sand)
            depth = rows - 1 - row
            if depth < low_sand:
                heap = min(inner, inner - 1 + (low_sand - depth) * 2 - 2)
                self._sand_row(art, middle, y, heap, sand, dark, False)
            art.set_at((middle - half, y), GLASS_LINE)
            art.set_at((middle + half, y), GLASS_LINE)
        if 0 < fill < 1 and not broken:
            for row in range(bulb - 1, rows - low_sand):
                if (row - phase) % STREAM_PHASES:
                    art.set_at((middle, plate + row), sand)
        self._shine(art, middle, plate, rows, widest)
        if broken:
            self._break(art, middle, plate, rows, sand)
        self._plates(art, w, h, plate)
        return art

    @staticmethod
    def _sand_row(
        art: pygame.Surface, middle: int, y: int, half: int, sand: Color, dark: Color, top: bool
    ) -> None:
        if half < 0:
            return
        art.fill(sand, (middle - half, y, half * 2 + 1, 1))
        if half > 1:
            art.fill(dark, (middle + half - half // 3, y, half // 3 + 1, 1))
        if top and half > 2:
            art.fill(dark, (middle - 1, y, 3, 1))

    @classmethod
    def _shine(
        cls, art: pygame.Surface, middle: int, plate: int, rows: int, widest: int
    ) -> None:
        for start in (1, rows // 2 + rows // 4):
            for row in range(start, start + max(1, rows // 8)):
                x = middle - cls.half_width(row, rows, widest) + (2 if rows > TALL else 1)
                art.set_at((x, plate + row), GLASS_SHINE)

    @staticmethod
    def _break(art: pygame.Surface, middle: int, plate: int, rows: int, sand: Color) -> None:
        clear = (0, 0, 0, 0)
        for row in range(rows // 5, rows // 2 - 1):
            reach = 3 + (row * 7) % 5
            art.fill(clear, (middle + 1 + (row * 5) % 4, plate + row, middle + reach, 1))
        for i in range(9):
            x = middle + 5 + (i * 11) % max(1, middle - 5)
            art.set_at((min(x, art.get_width() - 1), plate + rows - 1 - i % 2), sand)
            art.set_at((middle + 4 + (i * 5) % 9, plate + rows // 2 + i), GLASS_LINE)

    @staticmethod
    def _plates(art: pygame.Surface, w: int, h: int, plate: int) -> None:
        for y in (0, h - plate):
            art.fill(OUTLINE, (0, y, w, plate))
            if plate == 2:
                art.fill(BRASS_LIGHT if y == 0 else BRASS, (0, y, w, 1))
                art.fill(BRASS_DARK, (0, y + 1, w, 1))
                continue
            art.fill(BRASS_LIGHT, (1, y, w - 2, 1))
            art.fill(BRASS, (0, y + 1, w, 1))
            art.fill(BRASS_DARK, (0, y + 2, w, 1))
            art.fill(OUTLINE, (2, y + 3, w - 4, 1))
        if plate == 4:
            for x in (1, w - 3):
                art.fill(BRASS, (x, plate, 1, h - plate * 2))
                art.fill(BRASS_DARK, (x + 1, plate, 1, h - plate * 2))
