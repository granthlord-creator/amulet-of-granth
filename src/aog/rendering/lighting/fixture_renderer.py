"""
Classes or Structs:
    FixtureRenderer: Draws torches with living flames, glowing scorch marks and halos.

Purpose:
    This module shows where the light on a floor comes from.
    A flame that licks and leans makes a still dungeon feel inhabited.
    The halo around bright things makes them look hot instead of merely yellow.

Description:
    The sconces method draws below the light map, so remembered torches dim with their tile.
    The flames and halos methods draw above it with additive light, for visible things only.
    Flame frames are painted once as pixel art and kept, which is the Flyweight pattern.
"""

from __future__ import annotations

import math
from collections.abc import Iterable

import numpy as np
import pygame

from aog.core.types import Color
from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.lighting.constants import EMBER_FLICKER, TORCH_FLICKER
from aog.rendering.lighting.flicker import flicker
from aog.rendering.lighting.light_fixture import FixtureKind, LightFixture
from aog.rendering.lighting.light_source import LightSource
from aog.rendering.lighting.light_sprite_book import LightSpriteBook
from aog.rendering.lighting.window_painter import WindowPainter

FRAMES = 6
FRAME_RATE = 9.0
SCONCE_DARK, SCONCE_LIGHT = (44, 34, 34), (104, 84, 70)
TORCH_HALO = 44
EMBER_HALO = 18
SOURCE_HALO = 34
EMBER_COLOR = (90, 34, 10)
CANDLE_COLOR = (120, 76, 30)
WINDOW_LEFT, WINDOW_TOP = 3, 5
FLAME_LEFT, FLAME_TOP = 8, -4
# Width of the flame in pixels from the tip down, for its rim, its body and its heart.
RIM = (1, 1, 2, 3, 4, 5, 5, 4, 3)
BODY = (0, 0, 1, 1, 2, 3, 3, 3, 2)
HEART = (0, 0, 0, 0, 1, 1, 2, 2, 1)


class FixtureRenderer:
    def __init__(self, sprites: LightSpriteBook) -> None:
        self._sprites = sprites
        self._flames: dict[tuple[Color, int], pygame.Surface] = {}

    def sconces(
        self,
        screen: pygame.Surface,
        fixtures: tuple[LightFixture, ...],
        explored: np.ndarray,
        torch: Color,
        offset: tuple[int, int],
    ) -> None:
        for fixture in fixtures:
            if fixture.kind is FixtureKind.WINDOW and explored[fixture.x, fixture.y]:
                self._window(screen, fixture, offset)
            elif fixture.kind is FixtureKind.TORCH and explored[fixture.x, fixture.y]:
                x, y = fixture.x * TILE + offset[0], fixture.y * TILE + offset[1]
                pygame.draw.rect(screen, SCONCE_DARK, (x + 12, y + 14, 8, 10))
                pygame.draw.rect(screen, SCONCE_LIGHT, (x + 10, y + 12, 12, 4))
                pygame.draw.rect(screen, SCONCE_LIGHT, (x + 14, y + 16, 4, 6))
                screen.blit(self._flame(torch, 0), (x + FLAME_LEFT, y + FLAME_TOP))

    def flames(
        self,
        screen: pygame.Surface,
        world: World,
        fixtures: tuple[LightFixture, ...],
        torch: Color,
        offset: tuple[int, int],
        clock: float,
        moving: bool,
    ) -> None:
        for fixture in fixtures:
            if not world.visible[fixture.x, fixture.y]:
                continue
            x, y = fixture.x * TILE + offset[0], fixture.y * TILE + offset[1]
            if fixture.kind is FixtureKind.TORCH:
                frame = int(clock * FRAME_RATE + fixture.phase * 5) % FRAMES if moving else 0
                strength = flicker(clock, fixture.phase, TORCH_FLICKER if moving else 0.0)
                self._halo(screen, x + 16, y + 6, TORCH_HALO, torch, strength * 0.6)
                screen.blit(self._flame(torch, frame), (x + FLAME_LEFT, y + FLAME_TOP))
            elif fixture.kind is FixtureKind.WINDOW:
                self._window(screen, fixture, offset)
                self._halo(screen, x + 16, y + 16, TORCH_HALO, torch, 0.2)
            elif fixture.kind is FixtureKind.CANDLES:
                strength = flicker(clock, fixture.phase, TORCH_FLICKER if moving else 0.0)
                self._halo(screen, x + 16, y + 15, EMBER_HALO, CANDLE_COLOR, strength * 0.5)
            elif fixture.kind is FixtureKind.CAMPFIRE:
                strength = flicker(clock, fixture.phase, TORCH_FLICKER if moving else 0.0)
                self._halo(screen, x + 16, y + 14, TORCH_HALO, CANDLE_COLOR, strength * 0.8)
            elif fixture.kind is FixtureKind.EMBERS:
                amount = EMBER_FLICKER if moving else 0.0
                strength = flicker(clock * 0.5, fixture.phase, amount)
                self._halo(screen, x + 16, y + 15, EMBER_HALO, EMBER_COLOR, strength * 0.7)

    def halos(
        self, screen: pygame.Surface, lights: Iterable[LightSource], offset: tuple[int, int]
    ) -> None:
        for light in lights:
            if light.glow > 0:
                x, y = round(light.x) + offset[0], round(light.y) + offset[1]
                self._halo(screen, x, y, SOURCE_HALO, light.color, light.glow * light.strength)

    @staticmethod
    def _window(
        screen: pygame.Surface, fixture: LightFixture, offset: tuple[int, int]
    ) -> None:
        x, y = fixture.x * TILE + offset[0], fixture.y * TILE + offset[1]
        screen.blit(WindowPainter.picture(), (x + WINDOW_LEFT, y + WINDOW_TOP))

    def _halo(
        self, screen: pygame.Surface, x: int, y: int, radius: int, color: Color, strength: float
    ) -> None:
        sprite = self._sprites.round(radius, color, strength)
        screen.blit(sprite, (x - radius, y - radius), special_flags=pygame.BLEND_RGB_ADD)

    def _flame(self, torch: Color, frame: int) -> pygame.Surface:
        key = (torch, frame)
        if key not in self._flames:
            self._flames[key] = self._paint_flame(torch, frame)
        return self._flames[key]

    @staticmethod
    def _paint_flame(torch: Color, frame: int) -> pygame.Surface:
        """One pixel-art flame whose tip leans further than its foot."""
        surface = pygame.Surface((8, 10), pygame.SRCALPHA)
        turn = frame / FRAMES * math.tau
        peak = max(torch)
        rim = tuple(min(255, round(c * 235 / peak)) for c in torch)
        body = tuple(min(255, round(c + (255 - c) * 0.4)) for c in rim)
        heart = (255, 246, 206)
        shrink = (0, 1, 0, 2, 1, 0)[frame]
        for widths, color in ((RIM, rim), (BODY, body), (HEART, heart)):
            for row, width in enumerate(widths):
                if row < shrink or not width:
                    continue
                lean = math.sin(turn + row * 0.5) * (len(RIM) - row) * 0.16
                surface.fill(color, (round(4 - width / 2 + lean), row, width, 1))
        return pygame.transform.scale(surface, (16, 20))
