"""
Classes or Structs:
    CoatRenderer: Covers a creature's body in ice, stone, fire, venom or frost.

Purpose:
    This module makes a status visible on the creature itself.
    A frozen enemy stands in a block of ice and a petrified one turns grey.
    Fire and venom pulse over the body, and a slowed creature is rimed from the feet up.

Description:
    CoatRenderer paints a colour through the sprite's white shape; stone greys the sprite instead.
    Coats are kept together with the shape they were made for, and only a few at a time.
    The ice block is drawn around the coat with plain polygons.
"""

from __future__ import annotations

import math
from collections import OrderedDict

import pygame

from aog.core.types import Color
from aog.rendering.ailments.ailments import CHILL, FIRE, ICE, STONE, VENOM

MAX_COATS = 96
COLORS: dict[str, tuple[int, int, int, int]] = {
    ICE: (120, 200, 255, 120),
    FIRE: (255, 120, 30, 120),
    VENOM: (90, 220, 60, 105),
    CHILL: (150, 215, 255, 190),
}
PULSES = {FIRE: 9.0, VENOM: 3.5}
PULSE_LOW = 0.35
GLINT = (235, 250, 255)
GLINT_GAP, GRAIN_ALPHA = 13, 80
CRACK = (70, 68, 78)
ICE_FILL = (110, 190, 245, 70)
ICE_EDGE = (214, 242, 255, 235)
ICE_SHADE = (92, 150, 214, 200)
MARGIN = 4


class CoatRenderer:
    def __init__(self) -> None:
        self._coats: OrderedDict[tuple[int, str], tuple[pygame.Surface, pygame.Surface]] = (
            OrderedDict()
        )

    def draw(
        self,
        screen: pygame.Surface,
        coat: str,
        sprite: pygame.Surface,
        white: pygame.Surface,
        corner: tuple[float, float],
        clock: float,
    ) -> None:
        if not coat:
            return
        image = self._coat(sprite, white, coat)
        beat = PULSES.get(coat)
        if beat is not None:
            wave = (math.sin(clock * beat) + math.sin(clock * beat * 1.7)) / 4 + 0.5
            image.set_alpha(round(255 * (PULSE_LOW + (1 - PULSE_LOW) * wave)))
        screen.blit(image, corner)
        if coat == ICE:
            self._block(screen, white, corner)

    def _coat(self, sprite: pygame.Surface, white: pygame.Surface, coat: str) -> pygame.Surface:
        key = (id(white), coat)
        if key in self._coats:
            self._coats.move_to_end(key)
            return self._coats[key][1]
        if coat == STONE:
            image = pygame.transform.grayscale(sprite)
        else:
            image = white.copy()
            image.fill(COLORS[coat], special_flags=pygame.BLEND_RGBA_MULT)
        if coat in (ICE, STONE):
            self._grain(image, GLINT if coat == ICE else CRACK)
        elif coat == CHILL:
            self._fade_up(image)
        self._coats[key] = white, image
        if len(self._coats) > MAX_COATS:
            self._coats.popitem(last=False)
        return image

    @staticmethod
    def _grain(image: pygame.Surface, color: Color) -> None:
        """Slanted glints in ice, or cracks in stone, that stay inside the shape."""
        lines = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        width, height = image.get_size()
        for left in range(-height, width, GLINT_GAP):
            pygame.draw.line(lines, (*color, GRAIN_ALPHA), (left, height), (left + height, 0), 2)
        body = pygame.mask.from_surface(image, 40)
        inside = body.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
        lines.blit(inside, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        image.blit(lines, (0, 0))

    @staticmethod
    def _fade_up(image: pygame.Surface) -> None:
        """Rime is thick at the feet and gone at the chest."""
        width, height = image.get_size()
        veil = pygame.Surface((width, height), pygame.SRCALPHA)
        for y in range(height):
            share = max(0.0, (y / height - 0.4) / 0.6)
            veil.fill((255, 255, 255, round(255 * share)), pygame.Rect(0, y, width, 1))
        image.blit(veil, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    @staticmethod
    def _block(
        screen: pygame.Surface, white: pygame.Surface, corner: tuple[float, float]
    ) -> None:
        """A rough block of clear ice around the body."""
        body = white.get_bounding_rect().inflate(MARGIN * 2, MARGIN * 2)
        w, h = body.size
        glass = pygame.Surface((w, h), pygame.SRCALPHA)
        outline = [
            (w * 0.22, 0), (w * 0.7, 1), (w - 1, h * 0.24), (w - 2, h * 0.8),
            (w * 0.8, h - 1), (w * 0.14, h - 1), (0, h * 0.72), (1, h * 0.2),
        ]  # fmt: skip
        pygame.draw.polygon(glass, ICE_FILL, outline)
        pygame.draw.lines(glass, ICE_SHADE, False, outline[2:6], 2)
        pygame.draw.lines(glass, ICE_EDGE, False, [*outline[5:], *outline[:3]], 2)
        for x, top, low in ((0.24, 0.16, 0.5), (0.36, 0.12, 0.28)):
            pygame.draw.line(glass, ICE_EDGE, (w * x, h * low), (w * (x + 0.12), h * top), 2)
        screen.blit(glass, (corner[0] + body.x, corner[1] + body.y))
