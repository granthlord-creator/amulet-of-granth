"""
Classes or Structs:
    SandBackdrop: Animated menu background with a giant clock, dunes and falling sand.

Purpose:
    This module gives every menu screen the same place, a night desert inside an hourglass.
    Plain dark screens said nothing about what kind of game this is.
    Sharing one backdrop makes the menus feel like a single journey into the run.

Description:
    The scene is painted at a quarter of the window size and scaled up for large square pixels.
    Sky, dial and dunes are painted once, and only hands and grains are drawn each frame.
    Grain positions follow from the clock alone, so no state has to be kept.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.pixel_font import PixelFont
from aog.ui.theme.clock_painter import ClockPainter
from aog.ui.theme.constants import NIGHT, NIGHT_LIFT, SAND_DARK, SAND_DEEP

PIXEL = 4
WIDTH, HEIGHT = SCREEN_WIDTH // PIXEL, SCREEN_HEIGHT // PIXEL
DIAL_SIZE = 151
DIAL_CENTER = (WIDTH // 2, 80)
DIAL_LINE = (30, 30, 56)
DIAL_MARK = (46, 46, 82)
HAND = (58, 58, 100)
NUMERALS = (("XII", 0), ("III", 3), ("IX", 9))
GRAINS = 90
DUNE_LAYERS = ((148, 7, 41, (40, 30, 36)), (160, 6, 67, (58, 42, 40)), (170, 4, 29, SAND_DEEP))
DUNE_LIGHT = 1.35


class SandBackdrop:
    def __init__(self) -> None:
        self._scene = self._paint_scene()
        self._dunes = self._paint_dunes()

    def draw(self, screen: pygame.Surface, clock: float, dial: bool = True) -> None:
        art = pygame.Surface((WIDTH, HEIGHT))
        art.fill(NIGHT)
        if dial:
            art.blit(self._scene, (0, 0))
            self._draw_hands(art, clock)
        for i in range(GRAINS):
            speed = 14 + i % 7 * 5
            x = (i * 97 + int(clock * (i % 3))) % WIDTH
            y = int(i * 53 + clock * speed) % HEIGHT
            art.set_at((x, y), SAND_DARK if i % 4 == 0 else SAND_DEEP)
        art.blit(self._dunes, (0, 0))
        pygame.transform.scale(art, (SCREEN_WIDTH, SCREEN_HEIGHT), screen)

    @staticmethod
    def _draw_hands(art: pygame.Surface, clock: float) -> None:
        cx, cy = DIAL_CENTER
        for length, turns, width in ((54, clock // 1 / 5, 1), (44, clock / 60, 2), (28, 10.2, 3)):
            x, y = ClockPainter.tip(0, length, turns)
            pygame.draw.line(art, HAND, (cx, cy), (cx + x, cy + y), width)

    @staticmethod
    def _paint_scene() -> pygame.Surface:
        scene = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(HEIGHT // 2, HEIGHT):
            gap = max(1, 9 - (y - HEIGHT // 2) // 10)
            for x in range(y * 3 % gap, WIDTH, gap):
                scene.set_at((x, y), NIGHT_LIFT)
        ring = ClockPainter.ring(DIAL_SIZE, (DIAL_LINE, DIAL_MARK))
        scene.blit(ring, ring.get_rect(center=DIAL_CENTER))
        font = PixelFont(1)
        for label, hour in NUMERALS:
            x, y = ClockPainter.tip(0, DIAL_SIZE // 2 - 22, hour)
            image = font.render(label, False, DIAL_MARK)
            scene.blit(image, image.get_rect(center=(DIAL_CENTER[0] + x, DIAL_CENTER[1] + y + 1)))
        return scene

    @staticmethod
    def _paint_dunes() -> pygame.Surface:
        dunes = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for base, swell, length, color in DUNE_LAYERS:
            light = tuple(min(255, int(c * DUNE_LIGHT)) for c in color)
            for x in range(WIDTH):
                place = (x + base * 3) % (length * 2)
                slope = place / length if place < length else (length * 2 - place) / length
                top = round(base - swell * slope * slope * (3 - 2 * slope))
                dunes.fill(color, (x, top, 1, HEIGHT - top))
                if place < length:
                    dunes.fill(light, (x, top, 1, 1 + (x + top) % 2))
        return dunes
