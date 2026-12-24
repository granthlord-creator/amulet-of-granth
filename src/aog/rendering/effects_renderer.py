"""
Classes or Structs:
    EffectsRenderer: Draws decals, shock rings, particles and floating texts.

Purpose:
    This module turns the effect objects into pixels.
    Blood stains go under everything, while rings, particles and numbers go on top.
    Floating texts pop in large, settle and fade out.

Description:
    EffectsRenderer reads the EffectsLayer and leaves the particles to a ParticleRenderer.
    The decals method is called before entities and the overlay method after the fog of war.
    It runs on the main thread like every renderer.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.effects.effects_layer import EffectsLayer
from aog.effects.floating_text import FloatingText
from aog.rendering.constants import SHADOW
from aog.rendering.font_book import FontBook
from aog.rendering.particle_renderer import ParticleRenderer
from aog.rendering.reading_text import ReadingText

RING_COLOR = (255, 235, 190)


class EffectsRenderer:
    def __init__(self, fonts: FontBook, reading: ReadingText) -> None:
        self._fonts = fonts
        self._reading = reading
        self._particles = ParticleRenderer()

    @staticmethod
    def draw_decals(screen: pygame.Surface, effects: EffectsLayer, offset: tuple[int, int]) -> None:
        ox, oy = offset
        for x, y, color in effects.decals.values():
            pygame.draw.ellipse(
                screen, tuple(c // 2 for c in color), (x + ox - 11, y + oy + 2, 22, 10)
            )

    def draw_overlay(
        self,
        screen: pygame.Surface,
        effects: EffectsLayer,
        world: World,
        offset: tuple[int, int],
        glowing: bool,
    ) -> None:
        ox, oy = offset
        for ring in effects.rings:
            t = ring.progress
            pygame.draw.circle(
                screen,
                RING_COLOR,
                (ring.x + ox, ring.y + oy),
                int(10 + t * 46),
                max(1, int(6 * (1 - t))),
            )
        self._particles.draw(screen, effects.particles.active, world, offset, glowing)
        for text in effects.texts:
            self._draw_text(screen, text, ox, oy)

    def _draw_text(self, screen: pygame.Surface, text: FloatingText, ox: int, oy: int) -> None:
        a = text.fraction
        pop = 1.0 + max(0.0, a - 0.8) * 2.5
        font = self._fonts.get(self._reading.grow(text.size))
        image = font.render(text.text, True, text.color)
        if pop > 1.01:
            image = pygame.transform.scale_by(image, pop)
        image.set_alpha(int(255 * min(1.0, a * 2)))
        shadow = font.render(text.text, True, SHADOW)
        shadow.set_alpha(image.get_alpha())
        pos = (text.x + ox - image.get_width() / 2, text.y + oy - image.get_height() / 2)
        screen.blit(shadow, (pos[0] + 2, pos[1] + 2))
        screen.blit(image, pos)
