"""
Classes or Structs:
    ParticleRenderer: Draws particles as squares, streaks and puffs with an optional glow.

Purpose:
    This module gives sparks, embers and smoke their shapes on screen.
    Glowing particles add light to the picture, so many of them together look white hot.
    Drifting motes outside the hero's sight stay hidden.

Description:
    ParticleRenderer reads the shared ParticleStyle of each particle and stores nothing about it.
    Halos and puffs come from small caches of ready sprites, which is the Flyweight pattern.
    Colours are rounded for the caches, so the number of sprites stays small.
"""

from __future__ import annotations

from collections.abc import Iterable

import pygame

from aog.core.types import Color
from aog.ecs.world import World
from aog.effects.particle import Particle
from aog.effects.particle_style import ParticleShape
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from aog.rendering.lighting.light_sprite_book import LightSpriteBook

STREAK_TIME = 0.035
GLOW_REACH = 3
# New glows start faint, or a dense burst would turn white in every school.
GLOW_START = 0.2
TWINKLE_RATE = 9.0
PUFF_ALPHA = 80
MARGIN = 24


class ParticleRenderer:
    def __init__(self) -> None:
        self._glows = LightSpriteBook()
        self._puffs: dict[tuple[int, Color, int], pygame.Surface] = {}

    def draw(
        self,
        screen: pygame.Surface,
        particles: Iterable[Particle],
        world: World,
        offset: tuple[int, int],
        glowing: bool,
    ) -> None:
        ox, oy = offset
        width, height = world.visible.shape
        # Smoke lies under the sparks, so a fresh blast is bright and only then turns grey.
        for p in sorted(particles, key=self._is_spark):
            x, y = p.x + ox, p.y + oy
            if not (-MARGIN < x < SCREEN_WIDTH + MARGIN and -MARGIN < y < SCREEN_HEIGHT + MARGIN):
                continue
            style = p.style
            if style.veiled:
                tx, ty = int(p.x // TILE), int(p.y // TILE)
                if not (0 <= tx < width and 0 <= ty < height and world.visible[tx, ty]):
                    continue
            left = p.life / p.max_life
            if style.twinkle and (p.life * TWINKLE_RATE + p.max_life * 7) % 1 < 0.25:
                continue
            color = style.color_at(1 - left, p.color)
            size = max(1, int(p.size * (0.4 + 0.6 * left)))
            if style.shape is ParticleShape.PUFF:
                self._puff(screen, x, y, int(p.size * (3 - 1.6 * left)), color, left)
                continue
            if glowing and style.glow > 0:
                share = style.glow * left * min(1.0, GLOW_START + (1 - left) * 4)
                self._glow(screen, x, y, size * GLOW_REACH + 2, color, share)
            if style.shape is ParticleShape.STREAK:
                tail = (x - p.vx * STREAK_TIME, y - p.vy * STREAK_TIME)
                pygame.draw.line(screen, color, tail, (x, y), size)
            else:
                screen.fill(color, (x - size / 2, y - size / 2, size, size))

    @staticmethod
    def _is_spark(particle: Particle) -> bool:
        return particle.style.shape is not ParticleShape.PUFF

    def _glow(
        self, screen: pygame.Surface, x: float, y: float, radius: int, color: Color, share: float
    ) -> None:
        red, green, blue = (c // 32 * 16 for c in color)
        sprite = self._glows.round(radius, (red, green, blue), round(share * 4) / 4)
        screen.blit(sprite, (x - radius, y - radius), special_flags=pygame.BLEND_RGB_ADD)

    def _puff(
        self, screen: pygame.Surface, x: float, y: float, radius: int, color: Color, left: float
    ) -> None:
        red, green, blue = (c // 8 * 8 for c in color)
        radius, alpha = max(2, radius), int(left * 6) * PUFF_ALPHA // 6
        key = (radius, (red, green, blue), alpha)
        if key not in self._puffs:
            puff = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(puff, (red, green, blue, alpha), (radius, radius), radius)
            self._puffs[key] = puff
        screen.blit(self._puffs[key], (x - radius, y - radius))
