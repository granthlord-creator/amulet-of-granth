"""
Classes or Structs:
    ScreenOverlayRenderer: Draws the red hurt vignette and the blue rewind effect.

Purpose:
    This module tints the whole screen at dramatic moments.
    Taking damage flashes a red vignette around the edges.
    Rewinding time washes the screen blue with scan lines and a rewind symbol.

Description:
    ScreenOverlayRenderer builds the vignette once at a small size and scales it up smoothly.
    Both overlays read their strength from the ImpactTracker timers.
    Scan line jitter uses the cosmetic random stream, never the simulation's.
"""

from __future__ import annotations

import math
import random

import pygame

from aog.effects.constants import REWIND_FX_TIME
from aog.effects.impact_tracker import ImpactTracker
from aog.rendering.constants import CYAN, SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.text_renderer import TextRenderer


class ScreenOverlayRenderer:
    def __init__(self, text: TextRenderer, rng: random.Random) -> None:
        self._text = text
        self._rng = rng
        self._vignette = self._make_vignette()

    @staticmethod
    def _make_vignette() -> pygame.Surface:
        w, h = 64, 36
        small = pygame.Surface((w, h), pygame.SRCALPHA)
        for x in range(w):
            for y in range(h):
                d = math.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
                a = int(max(0.0, min(1.0, (d - 0.75) / 0.6)) ** 1.5 * 170)
                small.set_at((x, y), (200, 0, 0, a))
        return pygame.transform.smoothscale(small, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def draw(self, screen: pygame.Surface, impact: ImpactTracker) -> None:
        if impact.hurt > 0:
            self._vignette.set_alpha(int(255 * min(1.0, impact.hurt * 2.2)))
            screen.blit(self._vignette, (0, 0))
        if impact.rewind_fx > 0:
            self._draw_rewind(screen, impact.rewind_fx / REWIND_FX_TIME)

    def _draw_rewind(self, screen: pygame.Surface, a: float) -> None:
        tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        tint.fill((60, 110, 200, int(70 * a)))
        for y in range(0, SCREEN_HEIGHT, 4):
            jitter = self._rng.randint(-6, 6)
            pygame.draw.line(
                tint, (180, 220, 255, int(40 * a)), (jitter, y), (SCREEN_WIDTH + jitter, y)
            )
        screen.blit(tint, (0, 0))
        cx, cy = SCREEN_WIDTH // 2, 110
        for dx in (-70, -46):
            pygame.draw.polygon(
                screen, CYAN, [(cx + dx, cy), (cx + dx + 22, cy - 14), (cx + dx + 22, cy + 14)]
            )
        self._text.draw(screen, "REWIND", (cx - 16, cy - 16), CYAN, 34)
