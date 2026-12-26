"""
Classes or Structs:
    FallenRenderer: Draws slain monsters as they crumble.

Purpose:
    A monster that dies should not simply blink out.
    This renderer keeps its picture until the blow lands and then lets it fall to dust.
    The dust pattern follows the fat pixels of the art.

Description:
    FallenRenderer reads the fallen figures of the EffectStage.
    A figure loses its pixels in a fixed scattered order while its progress grows.
    Finished pictures are cached for each monster kind and each step.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from aog.effects.vfx.constants import ART_SCALE
from aog.rendering.constants import TILE
from aog.rendering.sprites.sprite_atlas import SpriteAtlas

if TYPE_CHECKING:
    from aog.effects.vfx.effect_stage import EffectStage

STEPS = 6


class FallenRenderer:
    def __init__(self, atlas: SpriteAtlas) -> None:
        self._atlas = atlas
        self._cache: dict[tuple[str, int], pygame.Surface] = {}

    def draw(
        self, screen: pygame.Surface, stage: EffectStage, offset: tuple[int, int]
    ) -> None:
        for figure in stage.fallen:
            step = int(figure.progress * STEPS)
            image = self._crumbled(figure.kind, min(step, STEPS - 1))
            px, py = figure.spot
            x = px - image.get_width() // 2 + offset[0]
            screen.blit(image, (x, py + TILE // 2 - image.get_height() + offset[1]))

    def _crumbled(self, kind: str, step: int) -> pygame.Surface:
        key = (kind, step)
        if key not in self._cache:
            image = self._atlas.monster(kind)[0].copy()
            for x in range(0, image.get_width(), ART_SCALE):
                for y in range(0, image.get_height(), ART_SCALE):
                    if (x * 7 + y * 13 + x * y) // ART_SCALE % STEPS < step:
                        image.fill((0, 0, 0, 0), (x, y, ART_SCALE, ART_SCALE))
            self._cache[key] = image
        return self._cache[key]
