"""
Classes or Structs:
    SandGauge: Row of small hourglasses that shows the Sands of Time.

Purpose:
    This module shows how many rewinds the player has left.
    Spending a Sand lets one glass run out, and a refill turns the glasses over.
    The change is easy to notice because it happens where the player already looks.

Description:
    SandGauge keeps one fill and one turn value per glass and eases them each frame.
    A spent glass has its sand below, so turning it over is exactly what a full glass looks like.
    It only reads counts from the HudState and draws with the shared HourglassPainter.
"""

from __future__ import annotations

import pygame

from aog.ui.theme import UiTheme

GLASS_SIZE = (11, 14)
SPACING = 28
ROOM = 244
DRAIN_TIME = 0.5
TURN_TIME = 0.4
STREAM_RATE = 12


class SandGauge:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self.fills: list[float] = []
        self._turning: list[float] = []
        self._last_clock = 0.0

    def advance(self, sand: int, max_sand: int, clock: float) -> None:
        """Let glasses run out or turn over until they match the real count."""
        dt, self._last_clock = max(0.0, clock - self._last_clock), clock
        while len(self.fills) < max_sand:
            self.fills.append(1.0 if len(self.fills) < sand else 0.0)
            self._turning.append(0.0)
        del self.fills[max_sand:], self._turning[max_sand:]
        for i, fill in enumerate(self.fills):
            self._turning[i] = max(0.0, self._turning[i] - dt / TURN_TIME)
            if i >= sand:
                self.fills[i] = max(0.0, fill - dt / DRAIN_TIME)
            elif fill < 1.0:
                self.fills[i], self._turning[i] = 1.0, 1.0

    def draw(
        self, screen: pygame.Surface, pos: tuple[int, int], sand: int, max_sand: int, clock: float
    ) -> None:
        self.advance(sand, max_sand, clock)
        width, height = GLASS_SIZE
        spacing = min(SPACING, ROOM // max(1, len(self.fills)))
        for i, fill in enumerate(self.fills):
            image = self._theme.hourglass.glass(width, height, fill, int(clock * STREAM_RATE))
            if self._turning[i] > 0:
                image = pygame.transform.rotate(image, self._turning[i] * 180)
            center = (pos[0] + width + i * spacing, pos[1] + height)
            screen.blit(image, image.get_rect(center=center))
