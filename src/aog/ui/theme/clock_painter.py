"""
Classes or Structs:
    ClockPainter: Paints pixel clock faces, hands and clock-style cooldown wipes.

Purpose:
    This module draws time as a clock wherever the interface shows it.
    The turn clock, the title backdrop and ability cooldowns all use these shapes.
    A hand that turns back during a rewind makes the time magic visible.

Description:
    Faces are painted once per size and cached, and hands are drawn over a copy each frame.
    A full circle is twelve turns, so the long hand steps one mark per turn.
    Wipes are pie shapes painted at art resolution and scaled up to keep square pixels.
"""

from __future__ import annotations

import math

import pygame

from aog.core.types import Color
from aog.ui.theme.constants import (
    BRASS,
    BRASS_DARK,
    BRASS_LIGHT,
    INK,
    OUTLINE,
    PARCHMENT,
    PARCHMENT_DARK,
    TIME,
    TIME_DARK,
    UNIT,
)

TURNS_PER_LAP = 12
RED_HAND = (178, 44, 44)


class ClockPainter:
    def __init__(self) -> None:
        self._faces: dict[int, pygame.Surface] = {}
        self._wipes: dict[tuple[int, int], pygame.Surface] = {}

    @staticmethod
    def tip(center: int, length: float, turns: float) -> tuple[int, int]:
        """Where a hand ends; zero turns points straight up."""
        angle = turns / TURNS_PER_LAP * math.tau
        return round(center + math.sin(angle) * length), round(center - math.cos(angle) * length)

    def watch(self, size: int, turn: float, ahead: int = 0, glow: bool = False) -> pygame.Surface:
        """A pocket watch of size art pixels; ahead draws ghost hands for peeked turns."""
        art = self._face(size).copy()
        center, reach = size // 2, size // 2 - 5
        for step in range(ahead, 0, -1):
            pygame.draw.line(art, TIME_DARK, (center, center), self.tip(center, reach, turn + step))
        laps = turn / TURNS_PER_LAP
        pygame.draw.line(art, INK, (center, center), self.tip(center, reach * 0.55, laps))
        hand = TIME_DARK if glow else RED_HAND
        pygame.draw.line(art, hand, (center, center), self.tip(center, reach, turn))
        art.fill(BRASS_DARK, (center - 1, center - 1, 3, 3))
        art.set_at((center, center), BRASS_LIGHT)
        if glow:
            pygame.draw.circle(art, TIME, (center, center), center - 1, 1)
        return pygame.transform.scale_by(art, UNIT)

    def wipe(self, size: int, fraction: float) -> pygame.Surface:
        """A dark pie that shrinks clockwise as a cooldown runs out; size is in art pixels."""
        steps = round(max(0.0, min(1.0, fraction)) * TURNS_PER_LAP * 2)
        key = (size, steps)
        if key not in self._wipes:
            art = pygame.Surface((size, size), pygame.SRCALPHA)
            middle = (size - 1) / 2
            limit = steps / (TURNS_PER_LAP * 2) * math.tau
            for x in range(size):
                for y in range(size):
                    angle = math.atan2(middle - x, middle - y) % math.tau
                    if angle < limit:
                        art.set_at((x, y), (6, 5, 12, 196))
            self._wipes[key] = pygame.transform.scale_by(art, UNIT)
        return self._wipes[key]

    @staticmethod
    def ring(size: int, colors: tuple[Color, Color]) -> pygame.Surface:
        """An unscaled, see-through dial for the menu backdrop."""
        art = pygame.Surface((size, size), pygame.SRCALPHA)
        line, mark = colors
        center = size // 2
        for radius, width in ((center - 1, 2), (center - 5, 1), (round(center * 0.62), 1)):
            pygame.draw.circle(art, line, (center, center), radius, width)
        for turn in range(TURNS_PER_LAP * 5):
            hour = turn % 5 == 0
            start = ClockPainter.tip(center, center - 7, turn / 5)
            end = ClockPainter.tip(center, center - (16 if hour else 9), turn / 5)
            pygame.draw.line(art, mark if hour else line, start, end, 3 if turn % 15 == 0 else 1)
        return art

    def _face(self, size: int) -> pygame.Surface:
        if size not in self._faces:
            art = pygame.Surface((size, size), pygame.SRCALPHA)
            center = size // 2
            pygame.draw.circle(art, OUTLINE, (center, center), center)
            pygame.draw.circle(art, BRASS, (center, center), center - 1)
            pygame.draw.circle(art, BRASS_LIGHT, (center, center), center - 1, 1, True, True)
            pygame.draw.circle(art, BRASS_DARK, (center, center), center - 2, 1)
            pygame.draw.circle(art, PARCHMENT, (center, center), center - 3)
            pygame.draw.circle(art, PARCHMENT_DARK, (center, center), center - 3, 1)
            for turn in range(TURNS_PER_LAP):
                art.set_at(self.tip(center, center - 5, turn), INK)
            self._faces[size] = art
        return self._faces[size]
